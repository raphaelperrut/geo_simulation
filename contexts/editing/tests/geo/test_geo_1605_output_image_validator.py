"""GEO-1605@1.10 output image validator: manifest cases, no leakage, real _execute wiring.

Fixtures are tiny (<= 64x64), deterministic (no time, no randomness beyond a fixed LCG seed)
and rebuilt by ``build_fixtures``; run this module as a script to rewrite the committed files.
"""

import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path
from typing import Any

import pytest

from contexts.editing.adapters.geo_1605_raster_decoder import RasterioOutputDecoder
from contexts.editing.application.geo_1203_quick_edit import EditBackendError, EditResult
from contexts.editing.application.geo_1605_output_image_validator import (
    OUTPUT_CORRUPT,
    OUTPUT_DIMENSION_MISMATCH,
    OUTPUT_EMPTY,
    OUTPUT_NOT_IMAGE,
    OUTPUT_OK,
    describe_output,
    validate_output_image,
)
from contexts.editing.tests.geo import test_geo_1203_quick_edit as q

pytestmark = pytest.mark.geo

FIXTURE_DIR = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-1605"
MANIFEST_PATH = FIXTURE_DIR / "manifest.json"
SEED = 1605
W, H, B = 8, 6, 3
DEC = RasterioOutputDecoder()


def _png(width: int, height: int, bands: int = 3) -> bytes:
    kind = {1: 0, 3: 2, 4: 6}[bands]
    rows = b"".join(
        b"\x00" + bytes((x * 7 + y * 13) % 256 for x in range(width * bands)) for y in range(height)
    )

    def chunk(tag: bytes, body: bytes) -> bytes:
        crc = zlib.crc32(tag + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, kind, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


def _geotiff() -> bytes:
    import numpy as np
    from rasterio.io import MemoryFile  # type: ignore[import-untyped]
    from rasterio.transform import from_origin  # type: ignore[import-untyped]

    data = np.arange(B * H * W, dtype="uint8").reshape(B, H, W)
    with MemoryFile() as memory:
        with memory.open(
            driver="GTiff", width=W, height=H, count=B, dtype="uint8",
            crs="EPSG:31983", transform=from_origin(380000, 7400000, 2, 3),
        ) as dst:  # fmt: skip
            dst.write(data)
        return bytes(memory.read())


def _random_bytes(n: int) -> bytes:
    state, out = SEED, bytearray()
    for _ in range(n):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        out.append((state >> 16) & 0xFF)
    out[0:4] = b"\x00\x01\x02\x03"  # never a known signature or text start
    return bytes(out)


def build_fixtures() -> dict[str, bytes]:
    valid = _png(W, H)
    return {
        "valid.png": valid,
        "valid.tif": _geotiff(),
        "truncated.png": valid[: len(valid) // 2],
        "random.bin": _random_bytes(64),
        "error.html": b"<!DOCTYPE html><html><body>502 Bad Gateway</body></html>\n",
        "error.json": b'{"error": "upstream failure", "status": 502}\n',
        "empty.bin": b"",
        "wrong.png": _png(W + 2, H),
        "short.rgb": bytes(range(W * H * B - 5)),
    }


CASES: dict[str, tuple[str, str, str]] = {
    # file: (caso, tipo, resultado_esperado)
    "valid.png": ("PNG valido", "encoded", OUTPUT_OK),
    "valid.tif": ("GeoTIFF valido", "encoded", OUTPUT_OK),
    "truncated.png": ("PNG truncado", "encoded", OUTPUT_CORRUPT),
    "random.bin": ("bytes aleatorios", "encoded", OUTPUT_NOT_IMAGE),
    "error.html": ("pagina HTML de erro", "encoded", OUTPUT_NOT_IMAGE),
    "error.json": ("JSON de erro", "encoded", OUTPUT_NOT_IMAGE),
    "empty.bin": ("vazio", "encoded", OUTPUT_EMPTY),
    "wrong.png": ("dimensao errada", "encoded", OUTPUT_DIMENSION_MISMATCH),
    "short.rgb": ("raster cru com tamanho errado", "raw", OUTPUT_DIMENSION_MISMATCH),
}


def build_manifest(files: dict[str, bytes]) -> dict[str, Any]:
    return {
        "issue": "GEO-1605",
        "fixture_type": "GEO_NUMERIC_FIXTURE",
        "synthetic": True,
        "grid": {"width": W, "height": H, "bands": B, "crs": "EPSG:31983"},
        "seed": SEED,
        "cases": [
            {
                "name": name,
                "sha256": hashlib.sha256(files[name]).hexdigest(),
                "caso": CASES[name][0],
                "resultado_esperado": CASES[name][2],
                "tipo": CASES[name][1],
                "largura": W,
                "altura": H,
                "bandas": B,
            }
            for name in CASES
        ],
    }


def _write_all() -> None:
    files = build_fixtures()
    for name, data in files.items():
        (FIXTURE_DIR / name).write_bytes(data)
    MANIFEST_PATH.write_text(json.dumps(build_manifest(files), indent=2) + "\n")


MANIFEST = json.loads(MANIFEST_PATH.read_text()) if MANIFEST_PATH.exists() else {"cases": []}


@pytest.mark.parametrize("case", MANIFEST["cases"], ids=lambda c: c["name"])
def test_manifest_case(case: dict[str, Any]) -> None:
    data = (FIXTURE_DIR / case["name"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == case["sha256"]
    assert len(data) <= 64 * 64 * 3 + 4096
    code = validate_output_image(
        data,
        case["largura"],
        case["altura"],
        case["bandas"],
        encoded=case["tipo"] == "encoded",
        decoder=DEC,
    )
    assert code == case["resultado_esperado"]


def test_manifest_covers_every_case_and_is_reproducible() -> None:
    assert [c["name"] for c in MANIFEST["cases"]] == list(CASES)
    rebuilt = build_fixtures()
    for case in MANIFEST["cases"]:
        if case["name"] != "valid.tif":  # GDAL writer bytes may vary by version: hash-pinned only
            assert hashlib.sha256(rebuilt[case["name"]]).hexdigest() == case["sha256"]


def test_valid_png_and_geotiff_pass() -> None:
    files = build_fixtures()
    assert (
        validate_output_image(files["valid.png"], W, H, B, encoded=True, decoder=DEC) == OUTPUT_OK
    )
    assert (
        validate_output_image(files["valid.tif"], W, H, B, encoded=True, decoder=DEC) == OUTPUT_OK
    )


def test_single_value_images_are_not_refused() -> None:
    assert validate_output_image(bytes(W * H * B), W, H, B, encoded=False) == OUTPUT_OK
    assert validate_output_image(b"\xff" * (W * H * B), W, H, B, encoded=False) == OUTPUT_OK


@pytest.mark.parametrize("first", [b"<", b"{", b"["])
def test_raw_raster_of_exact_size_with_text_like_first_byte_is_ok(first: bytes) -> None:
    data = first + b"\x01" * (W * H * B - 1)
    assert validate_output_image(data, W, H, B, encoded=False) == OUTPUT_OK


def test_raw_raster_of_exact_size_all_spaces_value_is_ok() -> None:
    assert validate_output_image(b"\x20" * (W * H * B), W, H, B, encoded=False) == OUTPUT_OK


def test_raw_html_with_unexpected_size_is_not_image() -> None:
    html = b"<html><body>error</body></html>"
    assert validate_output_image(html, W, H, B, encoded=False) == OUTPUT_NOT_IMAGE


def test_whitespace_only_is_empty_and_bom_text_is_not_image() -> None:
    assert validate_output_image(b" \n\t ", W, H, B, encoded=False) == OUTPUT_EMPTY
    assert (
        validate_output_image(b"\xef\xbb\xbf  [1]", W, H, B, encoded=True, decoder=DEC)
        == OUTPUT_NOT_IMAGE
    )
    assert (
        validate_output_image(b"x" * 9 + b"<html>", W, H, B, encoded=True, decoder=DEC)
        == OUTPUT_NOT_IMAGE
    )


def test_leading_skip_is_limited_to_eight_bytes() -> None:
    data = b" " * 9 + b"{" + b"\x01" * (W * H * B - 10)
    assert validate_output_image(data, W, H, B, encoded=False) == OUTPUT_OK


def test_oversized_inputs_are_refused_before_parsing() -> None:
    big = _png(W, H) + b"\x00" * (128 * 1024)
    assert validate_output_image(big, W, H, B, encoded=True, decoder=DEC) == OUTPUT_CORRUPT
    assert validate_output_image(bytes(W * H * B + 1), W, H, B, encoded=False) == (
        OUTPUT_DIMENSION_MISMATCH
    )


def test_garbage_after_valid_signature_is_corrupt() -> None:
    for sig in (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff\xe0", b"II*\x00", b"MM\x00*"):
        assert (
            validate_output_image(sig + b"\x01" * 40, W, H, B, encoded=True, decoder=DEC)
            == OUTPUT_CORRUPT
        )


def test_invalid_expectations_raise() -> None:
    with pytest.raises(ValueError):
        validate_output_image(b"x", -1, H, B, encoded=False)


def test_pure_no_state_between_calls() -> None:
    files = build_fixtures()
    first = [validate_output_image(d, W, H, B, encoded=True, decoder=DEC) for d in files.values()]
    second = [validate_output_image(d, W, H, B, encoded=True, decoder=DEC) for d in files.values()]
    assert first == second


def test_describe_output_has_only_size_and_hash() -> None:
    info = describe_output(b"secret-marker")
    assert set(info) == {"size", "sha256"}
    assert "secret" not in json.dumps(info)


class _ImageEditor(q.Editor):
    def __init__(self, image: bytes) -> None:
        super().__init__()
        self.image = image

    def edit(
        self, request: Any, mask: Any, compiled: Any, lic: Any, seed: int, planner: Any
    ) -> Any:
        self.seeds.append(seed)
        return EditResult(self.image, "ImageEditBackend", "rev", "dh", "audit-1", {}, "ph")


@pytest.mark.parametrize(
    ("payload", "code"),
    [
        (b"<html><body>error</body></html>", OUTPUT_NOT_IMAGE),
        (b'{"error": "x"}', OUTPUT_NOT_IMAGE),
        (b"", OUTPUT_EMPTY),
        (bytes(q.W * q.H * 3 - 1), OUTPUT_DIMENSION_MISMATCH),
    ],
)
def test_execute_refuses_invalid_output_and_persists_nothing(payload: bytes, code: str) -> None:
    svc = q.service(_ImageEditor(payload))
    with pytest.raises(EditBackendError) as caught:
        svc.submit(q.request())
    assert caught.value.reason_code == code
    assert svc._store.entries == {}  # type: ignore[attr-defined]


def test_error_never_leaks_the_refused_content() -> None:
    marker = b"<html>SECRET-MARKER-1605</html>"
    svc = q.service(_ImageEditor(marker))
    with pytest.raises(EditBackendError) as caught:
        svc.submit(q.request())
    text = f"{caught.value!s} {caught.value!r} {caught.value.args}"
    assert "SECRET-MARKER-1605" not in text
    assert marker.decode() not in text


if __name__ == "__main__":
    _write_all()
    sys.stdout.write("fixtures written\n")
