"""GEO-2301: composite PNG export (base + active server overlays + source notice).

Pure composition over numpy arrays: no network, no disk. Tile reading, grid planning and the
source-policy decision enter through the injected ports below. The order is fixed and fail-closed:
limits on the computed grid, then the source policy, and only then any tile read.
"""

import hashlib
import math
import struct
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Final, Protocol

import numpy as np
from numpy.typing import NDArray

MAX_EXPORT_TILES: Final = 1024
MAX_EXPORT_SIDE_PX: Final = 8192
MAX_EXPORT_OVERLAYS: Final = 32
MAX_EXPORT_ZOOM: Final = 30
MAX_SOURCE_NAME_CHARS: Final = 64
NOTICE_TEMPLATE: Final = "Fonte: {name} - uso sujeito aos termos da fonte"

type Pixels = NDArray[np.uint8]

_PNG_SIGNATURE: Final = b"\x89PNG\r\n\x1a\n"
_GLYPH_W, _GLYPH_H, _PAD = 5, 7, 4
_BANNER_BG: Final = (24, 24, 24)
_BANNER_FG: Final = (255, 255, 255)

# Classic 5x7 column-major font, ASCII 0x20..0x7E (LSB = top row).
_FONT_HEX: Final = (
    "0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649562050 0005030000 "
    "001c224100 0041221c00 2a1c7f1c2a 08083e0808 0050300000 0808080808 0060600000 2010080402 "
    "3e5149453e 00427f4000 4261514946 2141454b31 1814127f10 2745454539 3c4a494930 0171090503 "
    "3649494936 064949291e 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906 "
    "324979413e 7e1111117e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e4149497a "
    "7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e "
    "7f09090906 3e4151215e 7f09192946 4649494931 01017f0101 3f4040403f 1f2040201f 3f4038403f "
    "6314081463 0708700807 6151494543 007f414100 0204081020 0041417f00 0402010204 4040404040 "
    "0001020400 2054545478 7f48444438 3844444420 384444487f 3854545418 087e090102 0c5252523e "
    "7f08040478 00447d4000 2040443d00 7f10284400 00417f4000 7c04180478 7c08040478 3844444438 "
    "7c14141408 081414187c 7c08040408 4854545420 043f444020 3c4040207c 1c2040201c 3c4030403c "
    "4428102844 0c5050503c 4464544c44 0008364100 00007f0000 0041360800 1008081008"
)


def _glyphs() -> dict[str, tuple[int, ...]]:
    raw = "".join(_FONT_HEX.split())
    assert len(raw) == 95 * 10
    return {
        chr(0x20 + i): tuple(int(raw[i * 10 + j : i * 10 + j + 2], 16) for j in range(0, 10, 2))
        for i in range(95)
    }


_GLYPHS: Final = _glyphs()


class ExportError(Exception):
    """Typed export failure; ``code`` and ``status`` map directly to the HTTP problem."""

    code = "EXPORT_FAILED"
    status = 500


class InvalidExportRequestError(ExportError):
    code, status = "EXPORT_REQUEST_INVALID", 422


class ExportLimitError(ExportError):
    code, status = "EXPORT_LIMIT_EXCEEDED", 422


class BaseUnavailableError(ExportError):
    code, status = "EXPORT_BASE_UNAVAILABLE", 409


class OverlayUnavailableError(ExportError):
    code, status = "OVERLAY_UNAVAILABLE", 409


class ExportNotAllowedError(ExportError):
    code, status = "EXPORT_NOT_ALLOWED_BY_SOURCE_POLICY", 403

    def __init__(self, source_id: str) -> None:
        super().__init__("export denied by source policy")
        self.source_id = source_id


@dataclass(frozen=True)
class GridPlan:
    """Grid CALCULATED from bbox/zoom by the planner, never declared by the client."""

    tile_count: int
    width: int
    height: int


@dataclass(frozen=True)
class BaseSource:
    source_id: str
    source_name: str
    provider_policy_id: str | None
    owner_exception: bool
    license_text_hash: str | None
    external: bool = True


@dataclass(frozen=True)
class PolicyOutcome:
    allowed: bool
    decision: str
    policy_version: str


@dataclass(frozen=True)
class LayerRef:
    revision_id: str
    layer_order: int
    overlay_id: str | None


class ExportPorts(Protocol):
    """Read side. ``plan`` and ``source`` do no tile I/O; the readers are called after policy."""

    def plan(self, bbox: tuple[float, float, float, float], zoom: int) -> GridPlan: ...

    def source(self) -> BaseSource: ...

    def read_base(self, plan: GridPlan) -> Pixels:
        """RGB ``(height, width, 3)`` uint8 for the exact bbox window."""
        ...

    def read_overlay(self, layer: LayerRef, plan: GridPlan) -> Pixels:
        """RGBA ``(height, width, 4)`` uint8; raises ``OverlayUnavailableError`` on any gap."""
        ...


class PolicyPort(Protocol):
    def decide(self, source: BaseSource) -> PolicyOutcome: ...


@dataclass(frozen=True)
class ExportResult:
    png: bytes
    sha256: str
    metadata: Mapping[str, str]
    width: int
    height: int


def validate_request(bbox: Sequence[float], zoom: int) -> tuple[float, float, float, float]:
    if len(bbox) != 4 or isinstance(zoom, bool) or not isinstance(zoom, int):
        raise InvalidExportRequestError("malformed bbox or zoom")
    values = tuple(float(v) for v in bbox)
    if not all(math.isfinite(v) for v in values):
        raise InvalidExportRequestError("bbox must be finite")
    west, south, east, north = values
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise InvalidExportRequestError("bbox is inverted, empty or out of range")
    if not 0 <= zoom <= MAX_EXPORT_ZOOM:
        raise InvalidExportRequestError("zoom out of range")
    if (1 << zoom) * 256 > MAX_EXPORT_SIDE_PX * (1 << MAX_EXPORT_ZOOM):  # pragma: no cover
        raise InvalidExportRequestError("zoom overflows the pixel grid")
    return west, south, east, north


def check_limits(plan: GridPlan) -> None:
    if plan.tile_count < 1 or plan.width < 1 or plan.height < 1:
        raise InvalidExportRequestError("empty export grid")
    if (
        plan.tile_count > MAX_EXPORT_TILES
        or plan.width > MAX_EXPORT_SIDE_PX
        or plan.height > MAX_EXPORT_SIDE_PX
    ):
        raise ExportLimitError("export exceeds the tile or pixel limit")


def sanitize_text(text: str, limit: int = 256) -> str:
    """Printable Latin-1 only: no NUL, CR/LF or other control characters (tEXt-safe)."""
    cleaned = "".join(c if 0x20 <= ord(c) <= 0x7E or 0xA0 <= ord(c) <= 0xFF else " " for c in text)
    return " ".join(cleaned.split())[:limit]


def source_notice(source_name: str) -> str:
    name = sanitize_text(source_name, MAX_SOURCE_NAME_CHARS) or "desconhecida"
    return NOTICE_TEMPLATE.format(name=name)


def alpha_composite(base: Pixels, overlay: Pixels) -> Pixels:
    """Source-over of an RGBA overlay onto opaque RGB, integer arithmetic."""
    if base.shape[:2] != overlay.shape[:2] or base.shape[2] != 3 or overlay.shape[2] != 4:
        raise OverlayUnavailableError("overlay does not match the export grid")
    alpha = overlay[..., 3:4].astype(np.uint32)
    mixed = overlay[..., :3].astype(np.uint32) * alpha + base.astype(np.uint32) * (255 - alpha)
    return ((mixed + 127) // 255).astype(np.uint8)


def render_banner(width: int, text: str) -> Pixels:
    """Strip with ``text`` wrapped to ``width``; appended below the image, never over pixels."""
    scale = 2 if width >= 24 * (_GLYPH_W + 1) * 2 else 1
    advance = (_GLYPH_W + 1) * scale
    per_line = max(1, (width - 2 * _PAD) // advance)
    lines = [text[i : i + per_line] for i in range(0, len(text), per_line)] or [""]
    line_h = (_GLYPH_H + 2) * scale
    strip = np.empty((2 * _PAD + line_h * len(lines), width, 3), dtype=np.uint8)
    strip[:] = _BANNER_BG
    for row, line in enumerate(lines):
        top = _PAD + row * line_h
        for col, char in enumerate(line):
            columns = _GLYPHS.get(char, _GLYPHS["?"])
            left = _PAD + col * advance
            for dx, bits in enumerate(columns):
                for dy in range(_GLYPH_H):
                    if bits >> dy & 1:
                        y, x = top + dy * scale, left + dx * scale
                        strip[y : y + scale, x : min(x + scale, width)] = _BANNER_FG
    return strip


def _chunk(kind: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(kind + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)


def encode_png(pixels: Pixels, metadata: Mapping[str, str]) -> bytes:
    height, width, _ = pixels.shape
    raw = np.zeros((height, 1 + width * 3), dtype=np.uint8)
    raw[:, 1:] = pixels.reshape(height, width * 3)
    parts = [
        _PNG_SIGNATURE,
        _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
    ]
    for key, value in metadata.items():
        keyword = sanitize_text(key, 79).encode("latin-1")
        parts.append(
            _chunk(b"tEXt", keyword + b"\x00" + sanitize_text(value, 1024).encode("latin-1"))
        )
    parts.append(_chunk(b"IDAT", zlib.compress(raw.tobytes(), 6)))
    parts.append(_chunk(b"IEND", b""))
    return b"".join(parts)


def export_composite_png(
    *,
    project_id: str,
    bbox: Sequence[float],
    zoom: int,
    layers: Sequence[LayerRef],
    ports: ExportPorts,
    policy: PolicyPort,
) -> ExportResult:
    window = validate_request(bbox, zoom)
    if len(layers) > MAX_EXPORT_OVERLAYS:
        raise ExportLimitError("too many active overlays")
    plan = ports.plan(window, zoom)
    check_limits(plan)

    source = ports.source()
    outcome = policy.decide(source)
    if not outcome.allowed:  # fail-closed: nothing has been read, so no pixel can leak
        raise ExportNotAllowedError(source.source_id)

    base = ports.read_base(plan)
    if base.shape != (plan.height, plan.width, 3) or base.dtype != np.uint8:
        raise BaseUnavailableError("base does not match the export grid")
    ordered = sorted(layers, key=lambda layer: layer.layer_order)
    image = base
    for layer in ordered:
        overlay = ports.read_overlay(layer, plan)
        if overlay.dtype != np.uint8:
            raise OverlayUnavailableError("overlay has an invalid sample type")
        image = alpha_composite(image, overlay)

    metadata: dict[str, str] = {
        "project_id": project_id,
        "revision_ids": ",".join(layer.revision_id for layer in ordered),
        "source_id": source.source_id,
        "policy_version": outcome.policy_version,
        "decision": outcome.decision,
    }
    if source.external:
        notice = source_notice(source.source_name)
        metadata["source_notice"] = notice
        image = np.concatenate([image, render_banner(plan.width, notice)], axis=0)
    png = encode_png(image, metadata)
    return ExportResult(
        png, hashlib.sha256(png).hexdigest(), metadata, image.shape[1], image.shape[0]
    )
