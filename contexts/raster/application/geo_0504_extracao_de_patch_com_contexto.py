"""GEO-0504: patch extraction with context (ROI + margin, edge clipping, temp PNG, metadata).

Application layer: validates the ROI and margin, clips to the raster, reads the window through
the GEO-0502 WindowSource port and hands the pixels to a PngWriter port. rasterio/PNG I/O lives in
contexts/raster/adapters/geo_0504_extracao_de_patch_com_contexto.py (rule DEP003).

Conventions:
- ROI is either pixels (col_off, row_off, width, height) or bounds (left, bottom, right, top)
  in ``crs`` (default: the raster CRS). Bounds map to the pixels that touch them (the pixel that
  contains the max corner is included).
- The margin is an integer number of pixels added on every side, then clipped to the raster.
  Metadata reports the REAL margin applied per side after clipping and the original ROI window.
- The local transform is that of the clipped window (upper-left corner of its first pixel).
"""

import math
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from typing import Protocol

from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    MAX_BANDS,
    MAX_DIMENSION,
    Bounds,
    PreviewBand,
    extract_geotiff,
)
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import (
    MAX_WINDOW_SAMPLES,
    WindowReadResult,
    WindowSource,
    check_window_arguments,
    read_window_from_source,
)
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    CrsTransformFactory,
    convert_coordinate,
    world_to_pixel,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidCoordinateError,
    InvalidWindowError,
    PatchSpec,
    UnknownCrsError,
)
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform

# Pixel indices beyond this are rejected before any arithmetic with the margin.
MAX_PIXEL_INDEX = 2**31 - 1

PixelRoi = tuple[int, int, int, int]  # col_off, row_off, width, height


class PatchError(Exception):
    """Base domain error of the patch extraction (type/code only, never a path)."""


class InvalidRoiError(PatchError):
    """ROI is NaN/inf, empty, negative, non-integer, or outside the raster."""


class InvalidMarginError(PatchError):
    """Margin is not an integer >= 0 or exceeds the raster dimension."""


class TempFileError(PatchError):
    """The temporary PNG could not be created or written (no path in the message)."""


class PngWriter(Protocol):
    """Port: writes the patch as a temporary PNG, owned for the life of the context.

    The context manager yields an opaque location handle and MUST remove the file on exit
    (removal failure becomes a warning, never an exception).
    """

    def write(
        self, data: tuple[PreviewBand, ...], dtype: str, nodata: float | None
    ) -> AbstractContextManager[str]: ...


@dataclass(frozen=True)
class PatchMetadata:
    """Metadata of a patch; carries no filesystem path."""

    crs: str
    window: PatchSpec  # the clipped window actually read (pixels of the raster)
    roi_window: PatchSpec | None  # original ROI in pixels, None when entirely clipped
    margin_requested: int
    margin_applied: tuple[int, int, int, int]  # left, top, right, bottom (real, post-clip)
    transform: AffineTransform  # local transform of the patch
    bounds: Bounds
    nodata: float | None
    dtype: str
    band_count: int
    size: tuple[int, int]  # (width, height)


@dataclass(frozen=True)
class PatchResult:
    metadata: PatchMetadata
    data: tuple[PreviewBand, ...]
    png_location: str  # valid only inside the extraction context; never serialised

    def __repr__(self) -> str:
        return f"PatchResult(metadata={self.metadata!r})"


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _finite(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def check_margin(margin: int, grid: GridSpec) -> None:
    if not _is_int(margin) or margin < 0:
        raise InvalidMarginError("margin must be an integer >= 0")
    if margin > max(grid.width, grid.height):
        raise InvalidMarginError("margin exceeds the raster dimension")


def pixel_roi(roi: PixelRoi) -> PixelRoi:
    if len(roi) != 4 or not all(_is_int(v) for v in roi):
        raise InvalidRoiError("ROI values must be integers")
    col, row, width, height = roi
    if width <= 0 or height <= 0:
        raise InvalidRoiError("ROI must not be empty")
    if col < 0 or row < 0:
        raise InvalidRoiError("ROI offset must not be negative")
    if max(col, row, width, height) > MAX_PIXEL_INDEX:
        raise InvalidRoiError("ROI exceeds the pixel index range")
    return roi


def bounds_roi_to_pixels(
    grid: GridSpec,
    bounds: Bounds,
    *,
    roi_crs: str | None = None,
    crs_factory: CrsTransformFactory | None = None,
) -> PixelRoi:
    """Bounds (pre-CRS validated) -> pixel ROI, unclipped (may start outside the raster)."""
    if len(bounds) != 4 or not all(_finite(v) for v in bounds):
        raise InvalidRoiError("ROI bounds must be finite numbers")
    left, bottom, right, top = (float(v) for v in bounds)
    if right <= left or top <= bottom:
        raise InvalidRoiError("ROI must not be empty")
    corners = [(left, bottom), (right, bottom), (left, top), (right, top)]
    if roi_crs is not None and roi_crs != grid.crs:
        if crs_factory is None:
            raise UnknownCrsError("unknown CRS")
        corners = [convert_coordinate(crs_factory, roi_crs, grid.crs, c) for c in corners]
    elif roi_crs is not None and not roi_crs.strip():
        raise UnknownCrsError("unknown CRS")
    try:
        floors = [world_to_pixel(grid, c) for c in corners]
        inverse = AffineTransform.from_sequence(grid.transform)
        exact = [inverse.invert(x, y) for x, y in corners]
    except (InvalidCoordinateError, ArithmeticError):
        raise InvalidRoiError("ROI is outside the representable range") from None
    cols, rows = [p[0] for p in floors], [p[1] for p in floors]
    # A max edge lying exactly on a pixel boundary does not pull in the next pixel.
    col1 = max(math.ceil(e[0]) for e in exact)
    row1 = max(math.ceil(e[1]) for e in exact)
    col0, row0 = min(cols), min(rows)
    width, height = col1 - col0, row1 - row0
    if width <= 0 or height <= 0:
        raise InvalidRoiError("ROI must not be empty")
    if max(abs(col0), abs(row0), width, height) > MAX_PIXEL_INDEX:
        raise InvalidRoiError("ROI exceeds the pixel index range")
    return (col0, row0, width, height)


def clip_with_margin(grid: GridSpec, roi: PixelRoi, margin: int) -> tuple[PatchSpec, PatchSpec]:
    """Return (clipped window, original ROI window clipped to raster); ints only, no overflow."""
    col, row, width, height = roi
    c0, r0 = max(0, col - margin), max(0, row - margin)
    c1, r1 = min(grid.width, col + width + margin), min(grid.height, row + height + margin)
    if c1 <= c0 or r1 <= r0:
        raise InvalidRoiError("ROI outside the raster")
    window = PatchSpec(c0, r0, c1 - c0, r1 - r0)
    # ROI itself intersected with raster (it may be partially outside before the margin)
    rc0, rr0 = max(0, col), max(0, row)
    rc1, rr1 = min(grid.width, col + width), min(grid.height, row + height)
    if rc1 <= rc0 or rr1 <= rr0:
        raise InvalidRoiError("ROI outside the raster")
    return window, PatchSpec(rc0, rr0, rc1 - rc0, rr1 - rr0)


def extract_patch_from_source(
    src: WindowSource,
    writer: PngWriter,
    *,
    pixels: PixelRoi | None = None,
    bounds: Bounds | None = None,
    roi_crs: str | None = None,
    crs_factory: CrsTransformFactory | None = None,
    margin: int = 0,
    bands: int = 1,
) -> AbstractContextManager[PatchResult]:
    """Extract the patch and write its temporary PNG; the PNG lives until the context exits."""
    return _extract(src, writer, pixels, bounds, roi_crs, crs_factory, margin, bands)


@contextmanager
def _extract(
    src: WindowSource,
    writer: PngWriter,
    pixels: PixelRoi | None,
    bounds: Bounds | None,
    roi_crs: str | None,
    crs_factory: CrsTransformFactory | None,
    margin: int,
    bands: int,
) -> Iterator[PatchResult]:
    if (pixels is None) == (bounds is None):
        raise InvalidRoiError("give exactly one ROI: pixels or bounds")
    if pixels is not None:
        pixel_roi(pixels)  # pre-I/O validation
    if not _is_int(margin) or margin < 0:
        raise InvalidMarginError("margin must be an integer >= 0")
    if not _is_int(bands) or not 1 <= bands <= MAX_BANDS:
        raise InvalidWindowError("invalid band selection")
    if bounds is not None and (len(bounds) != 4 or not all(_finite(v) for v in bounds)):
        raise InvalidRoiError("ROI bounds must be finite numbers")

    grid = extract_geotiff(src).dataset.grid
    check_margin(margin, grid)
    if pixels is not None:
        roi = pixels
    else:
        assert bounds is not None
        roi = bounds_roi_to_pixels(grid, bounds, roi_crs=roi_crs, crs_factory=crs_factory)
    window, roi_window = clip_with_margin(grid, roi, margin)
    # Post-margin window against the dimension/sample budget (reuses GEO-0502 validation).
    check_window_arguments(window.col_off, window.row_off, window.width, window.height, bands)

    read: WindowReadResult = read_window_from_source(
        src, window.col_off, window.row_off, window.width, window.height,
        bands=bands,
    )  # fmt: skip
    applied = (
        roi_window.col_off - window.col_off,
        roi_window.row_off - window.row_off,
        (window.col_off + window.width) - (roi_window.col_off + roi_window.width),
        (window.row_off + window.height) - (roi_window.row_off + roi_window.height),
    )
    metadata = PatchMetadata(
        crs=read.dataset.grid.crs,
        window=window,
        roi_window=roi_window,
        margin_requested=margin,
        margin_applied=applied,
        transform=read.transform,
        bounds=read.bounds,
        nodata=read.nodata,
        dtype=read.dtype,
        band_count=read.band_count,
        size=(window.width, window.height),
    )
    with writer.write(read.data, read.dtype, read.nodata) as location:
        yield PatchResult(metadata=metadata, data=read.data, png_location=location)


__all__ = [
    "MAX_DIMENSION",
    "MAX_PIXEL_INDEX",
    "MAX_WINDOW_SAMPLES",
    "InvalidMarginError",
    "InvalidRoiError",
    "PatchError",
    "PatchMetadata",
    "PatchResult",
    "PngWriter",
    "TempFileError",
    "bounds_roi_to_pixels",
    "check_margin",
    "clip_with_margin",
    "extract_patch_from_source",
    "pixel_roi",
]
