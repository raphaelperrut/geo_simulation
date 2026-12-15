"""Decode a bounded local RGBA COG and reuse the GEO-0604 renderer."""

import math
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

import rasterio  # type: ignore[import-untyped]
from rasterio.enums import ColorInterp  # type: ignore[import-untyped]
from rasterio.errors import RasterioError  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_TILE_ZOOM,
    ORIGIN_SHIFT_M,
    TILE_SIZE,
    TileMatrixSet,
)
from contexts.raster.application.geo_0603_gerar_overlay_com_alpha import AlphaOverlay
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import (
    MAX_OVERLAY_DIMENSION,
    Bounds3857,
    cut_overlay_tiles,
)
from contexts.raster.domain.geospatial_reference import InvalidTilingOverlayError


@dataclass(frozen=True)
class CogGrid:
    crs: str
    transform: tuple[float, ...]
    bounds: Bounds3857
    nodata: float | None
    max_zoom: int


def _require_tiles(
    tiles: Iterator[tuple[int, int, int, bytes]],
) -> Iterator[tuple[int, int, int, bytes]]:
    first = next(tiles, None)
    if first is None:
        raise InvalidTilingOverlayError("overlay produced no visible tiles")
    yield first
    yield from tiles


def cut_cog(cog: bytes) -> tuple[CogGrid, Iterable[tuple[int, int, int, bytes]]]:
    try:
        # Read only the verified bytes. Disable sidecar discovery and PAM, and allow GTiff only.
        with (
            rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_PAM_ENABLED="NO"),
            MemoryFile(cog) as mem,
            mem.open(driver="GTiff") as src,
        ):
            transform = src.transform
            if (
                src.driver != "GTiff"
                or src.tags(ns="IMAGE_STRUCTURE").get("LAYOUT") != "COG"
                or src.crs is None
                or src.crs.to_epsg() != 3857
                or src.colorinterp
                != (ColorInterp.red, ColorInterp.green, ColorInterp.blue, ColorInterp.alpha)
                or src.dtypes != ("uint8",) * 4
                or src.nodata is not None
                or not (
                    1 <= src.width <= MAX_OVERLAY_DIMENSION
                    and 1 <= src.height <= MAX_OVERLAY_DIMENSION
                )
                or not all(math.isfinite(value) for value in transform[:6])
                or transform.b != 0
                or transform.d != 0
                or transform.a <= 0
                or transform.e >= 0
            ):
                raise InvalidTilingOverlayError("unsupported overlay COG grid")
            bounds: Bounds3857 = (
                src.bounds.left,
                src.bounds.bottom,
                src.bounds.right,
                src.bounds.top,
            )
            resolution = max(transform.a, -transform.e)
            zoom = max(
                0,
                min(
                    MAX_TILE_ZOOM,
                    math.ceil(math.log2(2 * ORIGIN_SHIFT_M / TILE_SIZE) - math.log2(resolution)),
                ),
            )
            overlay = AlphaOverlay(
                src.width, src.height, 0, src.read().transpose(1, 2, 0).tobytes()
            )
    except (RasterioError, ValueError) as exc:
        raise InvalidTilingOverlayError("invalid overlay COG") from exc
    grid = CogGrid("EPSG:3857", tuple(transform[:6]), bounds, None, zoom)
    tiles = cut_overlay_tiles(overlay, bounds, TileMatrixSet(0, zoom))
    return grid, _require_tiles((address.z, address.x, address.y, png) for address, png in tiles)
