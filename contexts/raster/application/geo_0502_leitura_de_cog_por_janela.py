"""GEO-0502: COG/GeoTIFF window read, overview selection and local window transform.

Application layer: validates the request and orchestrates a WindowSource port. The rasterio
I/O lives in contexts/raster/adapters/geo_0502_leitura_de_cog_por_janela.py (rule DEP003).

Conventions:
- ``overview_level`` is an index into ``dataset.pyramid.levels`` (``None`` = full resolution).
  The decimation factor is ``pyramid.levels[overview_level]``; no implicit fallback exists.
- Window offsets/sizes are pixels of the *selected level* grid.
- Pixel-is-area: the local transform origin is the upper-left corner of the window's first pixel.
"""

import math
from dataclasses import dataclass
from typing import Protocol

from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    MAX_BANDS,
    MAX_DIMENSION,
    Bounds,
    GeoTiffSource,
    PreviewBand,
    extract_geotiff,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidGeoTiffError,
    InvalidOverviewLevelError,
    InvalidWindowError,
    PatchSpec,
    RasterDataset,
    WindowTooLargeError,
)
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform

# Budget of samples (pixels x bands) a single window read may return: 4096 x 4096 x 1.
MAX_WINDOW_SAMPLES = 4096 * 4096

Coeffs = tuple[float, float, float, float, float, float]


@dataclass(frozen=True)
class WindowReadResult:
    dataset: RasterDataset
    window: PatchSpec  # in pixels of the selected level
    overview_level: int | None
    decimation: int  # 1 for full resolution
    level_size: tuple[int, int]  # (width, height) of the selected level
    transform: AffineTransform  # local transform of the window (pixel-is-area)
    bounds: Bounds  # (left, bottom, right, top) of the window
    nodata: float | None
    dtype: str
    band_count: int
    data: tuple[PreviewBand, ...]  # (bands, rows, cols)


class WindowSource(GeoTiffSource, Protocol):
    """Port: GeoTiffSource that can also size overviews and read a window."""

    def overview_size(self, index: int) -> tuple[int, int]: ...

    def read_window(
        self,
        overview_level: int | None,
        bands: int,
        col_off: int,
        row_off: int,
        width: int,
        height: int,
    ) -> tuple[PreviewBand, ...]: ...


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def check_window_arguments(col_off: int, row_off: int, width: int, height: int, bands: int) -> None:
    """Pure validation, run before any I/O."""
    if not all(_is_int(v) for v in (col_off, row_off, width, height, bands)):
        raise InvalidWindowError("window values must be integers")
    if col_off < 0 or row_off < 0:
        raise InvalidWindowError("window offset must not be negative")
    if width <= 0 or height <= 0:
        raise InvalidWindowError("window must not be empty")
    if not 1 <= bands <= MAX_BANDS:
        raise InvalidWindowError("invalid band selection")
    if (
        width > MAX_DIMENSION
        or height > MAX_DIMENSION
        or width * height * bands > (MAX_WINDOW_SAMPLES)
    ):
        raise WindowTooLargeError("window exceeds the sample budget")


def _scaled(coeffs: Coeffs, sx: float, sy: float) -> Coeffs:
    a, b, c, d, e, f = coeffs
    return (a * sx, b * sy, c, d * sx, e * sy, f)


def read_window_from_source(
    src: WindowSource,
    col_off: int,
    row_off: int,
    width: int,
    height: int,
    *,
    overview_level: int | None = None,
    bands: int = 1,
) -> WindowReadResult:
    check_window_arguments(col_off, row_off, width, height, bands)
    meta = extract_geotiff(src)
    dataset = meta.dataset
    if bands > meta.band_count:
        raise InvalidWindowError("invalid band selection")

    levels = dataset.pyramid.levels
    if overview_level is None:
        decimation = 1
        level_w, level_h = dataset.grid.width, dataset.grid.height
        level_coeffs: Coeffs = dataset.grid.transform
    else:
        if not _is_int(overview_level) or not 0 <= overview_level < len(levels):
            raise InvalidOverviewLevelError("overview level out of range")
        decimation = levels[overview_level]
        level_w, level_h = src.overview_size(overview_level)
        if level_w < 1 or level_h < 1:
            raise InvalidGeoTiffError("invalid GeoTIFF")
        level_coeffs = _scaled(
            dataset.grid.transform, dataset.grid.width / level_w, dataset.grid.height / level_h
        )

    level_grid = GridSpec(
        crs=dataset.grid.crs,
        transform=level_coeffs,
        width=level_w,
        height=level_h,
        rotated=dataset.grid.rotated,
    )
    window = PatchSpec(col_off, row_off, width, height)
    if not window.within(level_grid):
        raise InvalidWindowError("window outside the raster")

    level_affine = AffineTransform.from_sequence(level_coeffs)
    ox, oy = level_affine.apply(col_off, row_off)
    a, b, _, d, e, _ = level_coeffs
    local = AffineTransform.from_sequence((a, b, ox, d, e, oy))
    corners = [local.apply(c, r) for c, r in ((0, 0), (width, 0), (0, height), (width, height))]
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    bounds: Bounds = (min(xs), min(ys), max(xs), max(ys))
    if not all(math.isfinite(v) for v in bounds):
        raise InvalidGeoTiffError("invalid GeoTIFF")

    data = src.read_window(overview_level, bands, col_off, row_off, width, height)
    if (
        len(data) != bands
        or any(len(band) != height for band in data)
        or any(len(row) != width for band in data for row in band)
    ):
        raise InvalidGeoTiffError("invalid GeoTIFF")
    return WindowReadResult(
        dataset=dataset,
        window=window,
        overview_level=overview_level,
        decimation=decimation,
        level_size=(level_w, level_h),
        transform=local,
        bounds=bounds,
        nodata=meta.nodata,
        dtype=meta.dtype,
        band_count=bands,
        data=data,
    )
