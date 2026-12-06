"""GEO-0901 lote 5b: assemble a pixel-aligned mosaic from the AOI cache offline."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_TILE_ZOOM,
    ORIGIN_SHIFT_M,
    TILE_SIZE,
    TileAddress,
)
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    LonLatRoi,
    SourcePolicyPort,
    _copy_tile,  # pyright: ignore[reportPrivateUsage]
    _pixel_window,  # pyright: ignore[reportPrivateUsage]
    _window_bounds,  # pyright: ignore[reportPrivateUsage]
)
from contexts.raster.application.geo_0701_cache_aoi import (
    Clock,
    plan_aoi_tiles,
    sanitize_url_template,
)
from contexts.raster.domain.geo_0701_cache_aoi import (
    AoiRequest,
    AoiTooLargeError,
    InvalidAoiError,
    make_cache_key,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicCacheReadError,
    MosaicIncompleteError,
    MosaicPolicyDeniedError,
    MosaicTooLargeError,
)

MAX_MOSAIC_PIXELS = 64_000_000
MOSAIC_BANDS = 3
_REQUIRED_CAPABILITIES = ("can_view", "can_cache_temporarily")


class MosaicTileStore(Protocol):
    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        """Return encoded bytes, or None for missing/expired tiles."""
        ...


class TileDecoder(Protocol):
    def decode(self, content: bytes) -> bytes:
        """Return a 256x256 tile as row-major, interleaved uint8 RGB."""
        ...


@dataclass(frozen=True)
class Mosaic:
    pixels: bytes
    width: int
    height: int
    bands: int
    zoom: int
    bounds_3857: tuple[float, float, float, float]
    bounds_lonlat: LonLatRoi
    tiles_used: tuple[TileAddress, ...]


def build_mosaic(
    tenant: str,
    project: str,
    source_id: str,
    bbox: LonLatRoi,
    zoom: int,
    *,
    store: MosaicTileStore,
    decoder: TileDecoder,
    clock: Clock,
    url_template: str,
    catalog: SourcePolicyPort,
    provider_policy_id: str | None,
    owner_exception_source_ids: frozenset[str] = frozenset(),
    decision_context: Mapping[str, object] | None = None,
) -> Mosaic:
    """Crop to the smallest zoom-grid window enclosing the AOI, without resampling."""
    try:
        request = AoiRequest(tenant, project, source_id, bbox, zoom)
    except OverflowError:
        raise InvalidAoiError("bbox coordinates exceed the supported range") from None
    west, south, east, north = request.bbox
    if west >= east or south >= north or not 0 <= zoom <= MAX_TILE_ZOOM:
        raise InvalidAoiError("mosaic requires a non-empty bbox and a supported zoom")

    if source_id not in owner_exception_source_ids:
        try:
            at = clock.now()
            allowed = all(
                catalog.decide(provider_policy_id, capability, at, **dict(decision_context or {}))
                == "ALLOW"
                for capability in _REQUIRED_CAPABILITIES
            )
        except Exception:
            allowed = False
        if not allowed:
            raise MosaicPolicyDeniedError("source policy does not allow building the mosaic")

    try:
        tiles: tuple[TileAddress, ...] = plan_aoi_tiles(request).tiles
    except AoiTooLargeError as exc:
        raise MosaicTooLargeError(str(exc)) from None

    window = _pixel_window(request.bbox, zoom)
    x0, y0, x1, y1 = window
    width, height = x1 - x0, y1 - y0
    if width * height > MAX_MOSAIC_PIXELS:
        raise MosaicTooLargeError("mosaic exceeds the pixel budget")

    try:
        template = sanitize_url_template(url_template)
    except ValueError:
        raise InvalidAoiError("invalid tile URL template") from None

    pixels = bytearray(width * height * MOSAIC_BANDS)
    missing = 0
    for address in tiles:
        key = make_cache_key(tenant, project, source_id, zoom, address, template)
        try:
            content = store.get_tile(key, require_integrity=True)
        except InvalidTileError:
            raise InvalidTileError("cached tile failed integrity validation") from None
        except Exception:
            raise MosaicCacheReadError("cached tile could not be read") from None
        if content is None:
            missing += 1
            continue
        try:
            data = decoder.decode(content)
        except Exception:
            raise InvalidTileError("cached tile could not be decoded") from None
        if not isinstance(data, bytes) or len(data) != TILE_SIZE**2 * MOSAIC_BANDS:
            raise InvalidTileError("decoded tile does not match the required RGB layout")
        _copy_tile(pixels, data, address, window, MOSAIC_BANDS)

    if missing:
        raise MosaicIncompleteError(missing)
    resolution = 2.0 * ORIGIN_SHIFT_M / (TILE_SIZE << zoom)
    bounds_3857, bounds_lonlat = _window_bounds(window, zoom, resolution)
    return Mosaic(
        bytes(pixels), width, height, MOSAIC_BANDS, zoom, bounds_3857, bounds_lonlat, tiles
    )
