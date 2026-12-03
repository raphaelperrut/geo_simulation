"""Validate geospatial captures before reading or allocating a raster patch.

Premissa: "ROI acima do limite" = a área do ROI em pixels não pode exceder
MAX_WINDOW_SAMPLES (4096*4096, reuso de GEO-0502).
"""

import math
import re
from contextlib import AbstractContextManager
from dataclasses import replace
from typing import Protocol

from contexts.raster.application.geo_0501_leitura_de_geotiff import Bounds
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import (
    MAX_WINDOW_SAMPLES,
    WindowSource,
)
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    CrsTransformFactory,
    convert_coordinate,
)
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import (
    MAX_PIXEL_INDEX,
    InvalidRoiError,
    PatchResult,
    PixelRoi,
    PngWriter,
    bounds_roi_to_pixels,
    clip_with_margin,
    extract_patch_from_source,
)
from contexts.raster.domain.geospatial_reference import (
    AntimeridianError,
    CrsTransformError,
    GridSpec,
    InvalidCaptureCrsError,
    InvalidCaptureTransformError,
    MissingEpsgError,
    PolarLatitudeError,
    RoiTooLargeError,
    RoiWithoutAreaError,
    RotatedMapError,
)
from contexts.raster.domain.screen_map_raster_pixel import GEOGRAPHIC_CRS, AffineTransform

EPSG_CODE = re.compile(r"EPSG:[0-9]+")
ANTIMERIDIAN_STRATEGIES = ("NOT_APPLICABLE", "SPLIT", "WRAP")
POLAR_STRATEGIES = ("NOT_APPLICABLE", "LOCAL_PROJECTED_CRS", "REJECT")
ANTIMERIDIAN_LONGITUDE = 180.0
POLAR_LATITUDE = 85.0  # Same threshold as the Geospatial Reference Contract validator.
MAX_LATITUDE = 90.0


class CaptureCrs(CrsTransformFactory, Protocol):
    """Parse CRS identifiers and build transforms between their canonical strings."""

    def canonicalize(self, crs: str) -> str: ...


def _finite(value: float) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _pixel_edges(roi: PixelRoi) -> tuple[int, int, int, int]:
    if len(roi) != 4 or any(type(value) is not int for value in roi):
        raise RoiWithoutAreaError("ROI requires integer pixel coordinates and dimensions")
    col, row, width, height = roi
    if width <= 0 or height <= 0:
        raise RoiWithoutAreaError("ROI dimensions must be positive")
    # Bound operands and endpoints before any buffer allocation. With 31-bit
    # operands the calculations also fit signed int64.
    if max(abs(col), abs(row), width, height) > MAX_PIXEL_INDEX:
        raise RoiTooLargeError("ROI exceeds the pixel index range")
    right, bottom = col + width, row + height
    if max(right, bottom) > MAX_PIXEL_INDEX or width > MAX_WINDOW_SAMPLES // height:
        raise RoiTooLargeError("ROI exceeds the pixel index or area limit")
    return col, row, right, bottom


def _capture_affine(grid: GridSpec) -> AffineTransform:
    coeffs = grid.transform
    if len(coeffs) != 6 or not all(_finite(value) for value in coeffs):
        raise InvalidCaptureTransformError("capture requires six finite affine coefficients")
    a, b, _, d, e, _ = coeffs
    det = a * e - b * d
    if bool(b or d) != grid.rotated or not _finite(det) or det == 0:
        raise InvalidCaptureTransformError("capture affine is singular or inconsistent")
    if grid.rotated:
        raise RotatedMapError("rotated maps require a rectified grid")
    return AffineTransform.from_sequence(coeffs)


class CaptureValidator:
    def __init__(self, crs: CaptureCrs) -> None:
        self._crs = crs

    def _canonical_crs(self, crs: str, require_epsg: bool) -> str:
        if require_epsg and (not isinstance(crs, str) or not EPSG_CODE.fullmatch(crs)):
            raise MissingEpsgError("capture requires an explicit EPSG code")
        return self._crs.canonicalize(crs)

    def validate(
        self,
        grid: GridSpec,
        *,
        pixels: PixelRoi | None = None,
        bounds: Bounds | None = None,
        roi_crs: str | None = None,
        require_epsg: bool = False,
        antimeridian_strategy: str = "NOT_APPLICABLE",
        polar_strategy: str = "NOT_APPLICABLE",
    ) -> PixelRoi:
        """Validate one ROI and return its unclipped pixel window."""
        if (pixels is None) == (bounds is None) or (pixels is not None and roi_crs is not None):
            raise RoiWithoutAreaError("provide one ROI in pixels or map bounds")
        if antimeridian_strategy not in ANTIMERIDIAN_STRATEGIES:
            raise AntimeridianError("invalid antimeridian strategy")
        if polar_strategy not in POLAR_STRATEGIES:
            raise PolarLatitudeError("invalid polar strategy")

        affine = _capture_affine(grid)
        grid_crs = self._canonical_crs(grid.crs, require_epsg)
        if bounds is not None:
            if len(bounds) != 4 or not all(_finite(value) for value in bounds):
                raise RoiWithoutAreaError("ROI bounds must be finite")
            left, bottom, right, top = bounds
            if left >= right or bottom >= top:
                raise RoiWithoutAreaError("ROI bounds must enclose a positive area")
            source_crs = grid_crs if roi_crs is None else self._canonical_crs(roi_crs, require_epsg)
        else:
            assert pixels is not None
            col, row, right_col, bottom_row = _pixel_edges(pixels)
            if col < 0 or row < 0:
                raise RoiWithoutAreaError("pixel ROI offsets must be nonnegative")
            x0, y0 = affine.apply(col, row)
            x1, y1 = affine.apply(right_col, bottom_row)
            left, right = sorted((x0, x1))
            bottom, top = sorted((y0, y1))
            if left >= right or bottom >= top or not all(map(_finite, (left, bottom, right, top))):
                raise RoiWithoutAreaError("pixel ROI must enclose a finite map area")
            source_crs = grid_crs

        corners = ((left, bottom), (right, bottom), (left, top), (right, top))
        try:
            west_bottom, east_bottom, west_top, east_top = (
                convert_coordinate(self._crs, source_crs, GEOGRAPHIC_CRS, corner)
                for corner in corners
            )
            geographic_corners = (west_bottom, east_bottom, west_top, east_top)
        except CrsTransformError:
            raise RoiWithoutAreaError(
                "ROI corners cannot be converted to finite coordinates"
            ) from None
        if any(abs(lat) > MAX_LATITUDE for _, lat in geographic_corners):
            raise RoiWithoutAreaError("ROI corners are outside the geographic latitude range")
        crosses = any(abs(lon) > ANTIMERIDIAN_LONGITUDE for lon, _ in geographic_corners)
        if source_crs != GEOGRAPHIC_CRS:
            # Some projections return wrapped longitudes even with over-range output enabled.
            crosses |= any(
                west[0] - east[0] > ANTIMERIDIAN_LONGITUDE
                for west, east in ((west_bottom, east_bottom), (west_top, east_top))
            )
        if crosses and antimeridian_strategy == "NOT_APPLICABLE":
            raise AntimeridianError("capture requires an explicit split or wrap strategy")
        if polar_strategy != "LOCAL_PROJECTED_CRS" and any(
            abs(lat) >= POLAR_LATITUDE for _, lat in geographic_corners
        ):
            raise PolarLatitudeError("polar capture requires a local projected CRS strategy")

        if pixels is None:
            assert bounds is not None
            try:
                pixels = bounds_roi_to_pixels(
                    replace(grid, crs=grid_crs),
                    bounds,
                    roi_crs=source_crs,
                    crs_factory=self._crs,
                )
            except CrsTransformError:
                raise RoiWithoutAreaError("ROI cannot be projected onto the raster") from None
            except InvalidRoiError:
                raise RoiWithoutAreaError("ROI cannot be represented on the raster") from None
            _pixel_edges(pixels)
        try:
            clip_with_margin(grid, pixels, 0)
        except InvalidRoiError:
            raise RoiWithoutAreaError("ROI does not overlap the raster") from None
        return pixels

    def capture(
        self,
        source: WindowSource,
        writer: PngWriter,
        *,
        pixels: PixelRoi,
        require_epsg: bool = False,
        antimeridian_strategy: str = "NOT_APPLICABLE",
        polar_strategy: str = "NOT_APPLICABLE",
        margin: int = 0,
        bands: int = 1,
    ) -> AbstractContextManager[PatchResult]:
        """Validate the pixel ROI against source metadata and delegate patch extraction."""
        if source.crs is None:
            if require_epsg:
                raise MissingEpsgError("capture requires an explicit EPSG code")
            raise InvalidCaptureCrsError("invalid capture CRS")
        transform = source.transform
        if len(transform) != 6:
            raise InvalidCaptureTransformError("capture requires six affine coefficients")
        grid = GridSpec(
            source.crs, transform, source.width, source.height, bool(transform[1] or transform[3])
        )
        self.validate(
            grid,
            pixels=pixels,
            require_epsg=require_epsg,
            antimeridian_strategy=antimeridian_strategy,
            polar_strategy=polar_strategy,
        )
        return extract_patch_from_source(source, writer, pixels=pixels, margin=margin, bands=bands)
