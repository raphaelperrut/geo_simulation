"""Plan an aligned patch in the selected GEO-0502 window grid, without reading pixels."""

import math
from dataclasses import dataclass
from sys import float_info

from contexts.raster.application.geo_0501_leitura_de_geotiff import MAX_BANDS, MAX_DIMENSION
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import MAX_WINDOW_SAMPLES
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import MAX_PIXEL_INDEX
from contexts.raster.application.geo_0507_estimativa_de_resolucao_nativa import ResolutionAssessment
from contexts.raster.domain.geospatial_reference import (
    InvalidOverviewLevelError,
    InvalidPatchAlignmentError,
    InvalidPatchAspectRatioError,
    InvalidPatchHeadroomError,
    InvalidPixelBudgetError,
    InvalidResolutionError,
    RasterDataset,
)

# 16,777,216 samples × 8 bytes per float64 = 128 MiB of raw sample payload.
# Python containers and downstream processing have separate overhead.
MAX_PATCH_SAMPLES = MAX_WINDOW_SAMPLES
MAX_ASPECT_RATIO = 4096
MIN_ASPECT_RATIO = 1 / MAX_ASPECT_RATIO
MAX_PATCH_ALIGNMENT = 4096


@dataclass(frozen=True)
class PatchPlan:
    width: int
    height: int
    overview_level: int | None  # index in TilePyramid.levels, None for native resolution
    decimation: int
    usable_pixels: int


def _validate_resolution(dataset: RasterDataset, resolution: ResolutionAssessment) -> None:
    for value in (
        resolution.native_resolution,
        resolution.native_resolution_x,
        resolution.native_resolution_y,
        resolution.requested_resolution,
    ):
        if type(value) not in (int, float) or not 0 < value <= float_info.max:
            raise InvalidResolutionError("resolution must be positive and finite")
    if resolution.crs != dataset.grid.crs:
        raise InvalidResolutionError("resolution assessment does not match the grid CRS")
    if not resolution.compatible:
        raise InvalidResolutionError("requested resolution exceeds native detail")


def _level(
    dataset: RasterDataset,
    resolution: ResolutionAssessment,
    overview_sizes: tuple[tuple[int, int], ...],
) -> tuple[int | None, int, int, int]:
    width, height = dataset.grid.width, dataset.grid.height
    factors = dataset.pyramid.levels
    if len(overview_sizes) != len(factors):
        raise InvalidOverviewLevelError("overview sizes must match the pyramid")
    selected: tuple[int | None, int, int, int] = (None, 1, width, height)
    for index, (factor, (level_width, level_height)) in enumerate(
        zip(factors, overview_sizes, strict=True)
    ):
        if (
            type(factor) is not int
            or not 2 <= factor <= MAX_PIXEL_INDEX
            or type(level_width) is not int
            or type(level_height) is not int
            or not (1 <= level_width <= width and 1 <= level_height <= height)
            or (level_width, level_height) == (width, height)
        ):
            raise InvalidOverviewLevelError("invalid overview grid")
        # Use the actual level shape, as GEO-0502 does for the local transform.
        scale_x, scale_y = width / level_width, height / level_height
        if (
            factor > selected[1]
            and resolution.native_resolution_x <= resolution.requested_resolution / scale_x
            and resolution.native_resolution_y <= resolution.requested_resolution / scale_y
        ):
            selected = (index, factor, level_width, level_height)
    return selected


def plan_patch(
    dataset: RasterDataset,
    resolution: ResolutionAssessment,
    overview_sizes: tuple[tuple[int, int], ...],
    *,
    pixel_limit: int,
    aspect_ratio: float,
    alignment: int = 1,
    headroom: float = 0.0,
    bands: int = 1,
) -> PatchPlan:
    """Size a patch using GEO-0507's assessment and GEO-0502's overview shapes.

    Pass the sizes from WindowSource.overview_size in pyramid index order.
    Choose the coarsest compatible overview, then fit the requested width/height
    ratio to its grid and sample budget. Round each dimension down to alignment.
    """
    _validate_resolution(dataset, resolution)
    if type(bands) is not int or not 1 <= bands <= MAX_BANDS:
        raise InvalidPixelBudgetError("invalid band count")
    if (
        type(pixel_limit) is not int
        or not 1 <= pixel_limit <= MAX_PIXEL_INDEX // bands
        or pixel_limit > MAX_PATCH_SAMPLES // bands
    ):
        raise InvalidPixelBudgetError("pixel limit exceeds the available sample budget")
    if (
        type(aspect_ratio) not in (int, float)
        or not MIN_ASPECT_RATIO <= aspect_ratio <= MAX_ASPECT_RATIO
    ):
        raise InvalidPatchAspectRatioError("aspect ratio is outside the supported range")
    if type(headroom) not in (int, float) or not 0 <= headroom < 1:
        raise InvalidPatchHeadroomError("headroom must be finite and in [0, 1)")
    if type(alignment) is not int or not 1 <= alignment <= MAX_PATCH_ALIGNMENT:
        raise InvalidPatchAlignmentError("alignment is outside the supported range")

    width, height = dataset.grid.width, dataset.grid.height
    if (
        type(width) is not int
        or type(height) is not int
        or not (1 <= width <= MAX_DIMENSION and 1 <= height <= MAX_DIMENSION)
        or width % alignment
        or height % alignment
    ):
        raise InvalidPatchAlignmentError("alignment must divide the source grid dimensions")

    usable_pixels = pixel_limit - math.ceil(pixel_limit * headroom)
    # Work in aligned cells using division before any dimension products.
    cells = usable_pixels // alignment // alignment
    if cells == 0:
        raise InvalidPixelBudgetError("budget cannot fit one aligned cell")

    level, factor, width, height = _level(dataset, resolution, overview_sizes)
    if width % alignment or height % alignment:
        raise InvalidPatchAlignmentError("alignment must divide the selected grid dimensions")
    max_width, max_height = width // alignment, height // alignment
    width_cells = math.floor(
        min(math.sqrt(cells * aspect_ratio), max_width, max_height * aspect_ratio)
    )
    height_cells = math.floor(
        min(math.sqrt(cells / aspect_ratio), max_height, max_width / aspect_ratio)
    )
    if (
        width_cells < 1
        or height_cells < 1
        or width_cells > cells // height_cells
        or max(width_cells, height_cells) > MAX_PIXEL_INDEX // alignment
    ):
        raise InvalidPixelBudgetError("budget and grid cannot fit the aligned aspect ratio")

    return PatchPlan(
        width_cells * alignment, height_cells * alignment, level, factor, usable_pixels
    )
