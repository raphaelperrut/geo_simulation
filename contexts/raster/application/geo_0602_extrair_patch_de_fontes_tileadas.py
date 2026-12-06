"""GEO-0602: extract a ROI + context margin patch from a tiled source (stdlib only).

The source policy is checked (fail-closed) before any tile is requested. Tiles come from an
injectable ``TileSource`` port: decoding PNG or touching the network belongs to the adapter,
never to this module. Each needed tile is read at most once, validated, copied, and written
into an in-memory crop of the global pixel grid (no file on disk). Any failure aborts with an
explicit error; a partial mosaic is never returned.
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from contexts.raster.application.geo_0508_pixel_budget_e_tamanho_adaptativo_de_patch import (
    MAX_PATCH_SAMPLES,
)
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_LATITUDE,
    MAX_LONGITUDE,
    MAX_TILE_ZOOM,
    MAX_TILES_PER_REQUEST,
    ORIGIN_SHIFT_M,
    TILE_SIZE,
    TileAddress,
    TileMatrixSet,
    _fraction_x,  # pyright: ignore[reportPrivateUsage]
    _grid_y,  # pyright: ignore[reportPrivateUsage]
    _lat_from_fraction,  # pyright: ignore[reportPrivateUsage]
)
from contexts.raster.domain.geospatial_reference import (
    InvalidTilePatchRoiError,
    TileFetchError,
    TilePatchBudgetExceededError,
    TilePatchPolicyDeniedError,
    UnexpectedTileFormatError,
)

SUPPORTED_BANDS = (3, 4)
# can_use_for_inference is attestation-gated: the owner attestation arrives via decision_context.
REQUIRED_CAPABILITIES = ("can_view", "can_cache_temporarily", "can_use_for_inference")
MAX_MARGIN_PIXELS = 1 << 16
_TILE_PIXELS = TILE_SIZE * TILE_SIZE

LonLatRoi = tuple[float, float, float, float]  # west, south, east, north (degrees)
Margins = tuple[int, int, int, int]  # left, top, right, bottom (pixels)


class TileSource(Protocol):
    def read_tile(self, address: TileAddress) -> bytes:
        """Decoded 256x256 tile: row-major interleaved uint8, 3 or 4 bands (len = 65536*bands)."""
        ...


@dataclass(frozen=True)
class TilePatch:
    pixels: bytes  # row-major interleaved uint8
    width: int
    height: int
    bands: int
    zoom: int
    bounds_3857: tuple[float, float, float, float]  # min_x, min_y, max_x, max_y
    bounds_lonlat: tuple[float, float, float, float]  # west, south, east, north
    tiles: tuple[TileAddress, ...]  # tiles fetched, row-major
    requested_margin: int
    applied_margin: Margins  # left, top, right, bottom (clipped at the world edges)


class SourcePolicyPort(Protocol):
    """Structural port satisfied by the catalog's SourcePolicyCatalog (injected by the caller)."""

    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **kwargs: object
    ) -> str: ...


def _is_int(value: object) -> bool:
    return type(value) is int


def _check_policy(
    catalog: SourcePolicyPort,
    provider_policy_id: str | None,
    at: datetime,
    context: Mapping[str, object] | None,
) -> None:
    try:
        for capability in REQUIRED_CAPABILITIES:
            decision = catalog.decide(provider_policy_id, capability, at, **dict(context or {}))
            if decision != "ALLOW":
                raise TilePatchPolicyDeniedError(f"source policy denies {capability}")
    except TilePatchPolicyDeniedError:
        raise
    except Exception as exc:  # fail-closed: any evaluation problem is a denial
        raise TilePatchPolicyDeniedError("source policy could not be evaluated") from exc


def _check_roi(roi: LonLatRoi) -> LonLatRoi:
    if not isinstance(roi, tuple) or len(roi) != 4:
        raise InvalidTilePatchRoiError("roi must be (west, south, east, north)")
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in roi):
        raise InvalidTilePatchRoiError("roi values must be finite numbers")
    west, south, east, north = (float(v) for v in roi)
    if west > east:
        raise InvalidTilePatchRoiError("roi crosses the antimeridian (west > east); unsupported")
    if south > north:
        raise InvalidTilePatchRoiError("roi must satisfy south <= north")
    if west < -MAX_LONGITUDE or east > MAX_LONGITUDE:
        raise InvalidTilePatchRoiError("roi longitude outside [-180, 180]")
    if south < -MAX_LATITUDE or north > MAX_LATITUDE:
        raise InvalidTilePatchRoiError("roi latitude beyond the WebMercator pole limit")
    return west, south, east, north


def _check_request(zoom: object, margin: object, bands: object, tms: TileMatrixSet) -> None:
    if not _is_int(zoom) or not 0 <= zoom <= MAX_TILE_ZOOM:  # type: ignore[operator]
        raise InvalidTilePatchRoiError(f"zoom must be an integer in [0, {MAX_TILE_ZOOM}]")
    if not tms.min_zoom <= zoom <= tms.max_zoom:  # type: ignore[operator]
        raise InvalidTilePatchRoiError("zoom outside the tile matrix set range")
    if not _is_int(margin) or not 0 <= margin <= MAX_MARGIN_PIXELS:  # type: ignore[operator]
        raise InvalidTilePatchRoiError(f"margin must be an integer in [0, {MAX_MARGIN_PIXELS}]")
    if not _is_int(bands) or bands not in SUPPORTED_BANDS:
        raise InvalidTilePatchRoiError("bands must be 3 or 4")


def _tile_ceiling(tms: TileMatrixSet, bands: int) -> int:
    """Most tiles any patch inside the sample budget can touch (misaligned by one tile)."""
    side = math.isqrt(MAX_PATCH_SAMPLES // bands)
    budget_cap = (side // TILE_SIZE + 2) ** 2
    return min(tms.max_tiles, MAX_TILES_PER_REQUEST, budget_cap)


def _validate_tile(tile: object, address: TileAddress, bands: int) -> bytes:
    if not isinstance(tile, (bytes, bytearray)) or len(tile) != _TILE_PIXELS * bands:
        raise UnexpectedTileFormatError(
            f"tile {address.z}/{address.x}/{address.y} is not 256x256 uint8 with {bands} bands"
        )
    return bytes(tile)  # copy: never retain a reference to the source buffer


def _pixel_window(roi: LonLatRoi, zoom: int) -> tuple[int, int, int, int]:
    west, south, east, north = roi
    world = TILE_SIZE << zoom
    x0 = min(max(math.floor(_fraction_x(west) * world), 0), world - 1)
    x1 = min(max(math.ceil(_fraction_x(east) * world), x0 + 1), world)
    y0 = min(max(math.floor(_grid_y(north, world)), 0), world - 1)
    y1 = min(max(math.ceil(_grid_y(south, world)), y0 + 1), world)
    return x0, y0, x1, y1


def _copy_tile(
    out: bytearray,
    data: bytes,
    address: TileAddress,
    window: tuple[int, int, int, int],
    bands: int,
) -> None:
    x0, y0, x1, y1 = window
    width = x1 - x0
    gx, gy = address.x * TILE_SIZE, address.y * TILE_SIZE
    ix0, ix1 = max(x0, gx), min(x1, gx + TILE_SIZE)
    iy0, iy1 = max(y0, gy), min(y1, gy + TILE_SIZE)
    span = (ix1 - ix0) * bands
    for gy_row in range(iy0, iy1):
        src = ((gy_row - gy) * TILE_SIZE + (ix0 - gx)) * bands
        dst = ((gy_row - y0) * width + (ix0 - x0)) * bands
        out[dst : dst + span] = data[src : src + span]


def _window_bounds(
    window: tuple[int, int, int, int], zoom: int, resolution: float
) -> tuple[tuple[float, float, float, float], LonLatRoi]:
    x0, y0, x1, y1 = window
    world = TILE_SIZE << zoom
    bounds_3857 = (
        -ORIGIN_SHIFT_M + x0 * resolution,
        ORIGIN_SHIFT_M - y1 * resolution,
        -ORIGIN_SHIFT_M + x1 * resolution,
        ORIGIN_SHIFT_M - y0 * resolution,
    )
    bounds_lonlat = (
        x0 / world * 360.0 - MAX_LONGITUDE,
        _lat_from_fraction(y1 / world),
        x1 / world * 360.0 - MAX_LONGITUDE,
        _lat_from_fraction(y0 / world),
    )
    return bounds_3857, bounds_lonlat


def extract_tile_patch(
    source: TileSource,
    roi: LonLatRoi,
    zoom: int,
    margin_pixels: int,
    *,
    bands: int,
    catalog: SourcePolicyPort,
    provider_policy_id: str | None,
    at: datetime,
    tms: TileMatrixSet | None = None,
    decision_context: Mapping[str, object] | None = None,
) -> TilePatch:
    """Extract exactly ROI + margin (clipped at the world edges) from ``source``."""
    _check_policy(catalog, provider_policy_id, at, decision_context)
    roi = _check_roi(roi)
    matrix = tms if tms is not None else TileMatrixSet(0, MAX_TILE_ZOOM)
    _check_request(zoom, margin_pixels, bands, matrix)
    resolution = matrix.resolution(zoom)

    world = TILE_SIZE << zoom
    x0, y0, x1, y1 = _pixel_window(roi, zoom)

    cx0, cy0 = max(x0 - margin_pixels, 0), max(y0 - margin_pixels, 0)
    cx1, cy1 = min(x1 + margin_pixels, world), min(y1 + margin_pixels, world)
    applied = (x0 - cx0, y0 - cy0, cx1 - x1, cy1 - y1)
    width, height = cx1 - cx0, cy1 - cy0
    if width * height * bands > MAX_PATCH_SAMPLES:
        raise TilePatchBudgetExceededError("patch exceeds the sample budget (pixels x bands)")

    tx0, tx1 = cx0 // TILE_SIZE, (cx1 - 1) // TILE_SIZE
    ty0, ty1 = cy0 // TILE_SIZE, (cy1 - 1) // TILE_SIZE
    count = (tx1 - tx0 + 1) * (ty1 - ty0 + 1)
    if count > _tile_ceiling(matrix, bands):
        raise TilePatchBudgetExceededError(f"patch needs {count} tiles, over the tile ceiling")
    tiles = tuple(
        dict.fromkeys(
            TileAddress(zoom, tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)
        )
    )

    out = bytearray(width * height * bands)
    window = (cx0, cy0, cx1, cy1)
    for address in tiles:
        try:
            raw = source.read_tile(address)
        except Exception as exc:  # never leak raw source errors or partial mosaics
            raise TileFetchError(
                f"tile {address.z}/{address.x}/{address.y} could not be fetched"
            ) from exc
        data = _validate_tile(raw, address, bands)
        _copy_tile(out, data, address, window, bands)

    bounds_3857, bounds_lonlat = _window_bounds(window, zoom, resolution)
    return TilePatch(
        pixels=bytes(out),
        width=width,
        height=height,
        bands=bands,
        zoom=zoom,
        bounds_3857=bounds_3857,
        bounds_lonlat=bounds_lonlat,
        tiles=tiles,
        requested_margin=margin_pixels,
        applied_margin=applied,
    )
