"""Geospatial Reference domain: frozen values for the Raster aggregates.

Aggregates: RasterDataset, GridSpec, PatchSpec, TilePyramid. No runtime I/O.
"""

from dataclasses import dataclass

CATEGORICAL = "CATEGORICAL"
MASK = "MASK"
CONTINUOUS = "CONTINUOUS"
ALLOWED_METHODS = {
    CATEGORICAL: ("NEAREST",),
    MASK: ("NEAREST", "COVERAGE"),
    CONTINUOUS: ("BILINEAR", "CUBIC"),
}


def allowed_methods(data_kind: str) -> tuple[str, ...]:
    """Resampling methods permitted for a data kind (ADR-023)."""
    return ALLOWED_METHODS[data_kind]


@dataclass(frozen=True)
class GridSpec:
    """Immutable grid definition in the source CRS."""

    crs: str
    transform: tuple[float, float, float, float, float, float]
    width: int
    height: int
    rotated: bool

    def __post_init__(self) -> None:
        if self.width < 1 or self.height < 1:
            raise ValueError("grid dimensions must be positive")
        shear = self.transform[1] != 0 or self.transform[3] != 0
        if shear != self.rotated:
            raise ValueError("rotated grid must be declared, never treated as north-up")


@dataclass(frozen=True)
class PatchSpec:
    """Window over a grid, in pixels."""

    col_off: int
    row_off: int
    width: int
    height: int

    def __post_init__(self) -> None:
        if self.col_off < 0 or self.row_off < 0 or self.width < 1 or self.height < 1:
            raise ValueError("patch must be a positive in-grid window")

    def within(self, grid: GridSpec) -> bool:
        return self.col_off + self.width <= grid.width and self.row_off + self.height <= grid.height


@dataclass(frozen=True)
class TilePyramid:
    """Overview levels (decimation factors >= 2) of a grid."""

    levels: tuple[int, ...]

    def __post_init__(self) -> None:
        if any(level < 2 for level in self.levels):
            raise ValueError("overview levels must be >= 2")
        if len(set(self.levels)) != len(self.levels):
            raise ValueError("overview levels must be unique")


@dataclass(frozen=True)
class RasterDataset:
    """Dataset aggregate root: grid, pyramid and explicit pixel semantics."""

    grid: GridSpec
    pyramid: TilePyramid
    nodata_policy: str
    alpha_policy: str
    partial_pixel_policy: str
    antimeridian_strategy: str
    polar_strategy: str


class GeoTiffReadError(Exception):
    """Base domain error for GeoTIFF reading (GEO-0501)."""


class InvalidGeoTiffError(GeoTiffReadError):
    """The file cannot be opened or is not a readable GeoTIFF."""


class MissingCrsError(GeoTiffReadError):
    """The raster has no CRS (crs is None)."""


class MissingGeoreferenceError(GeoTiffReadError):
    """The raster has an absent, identity or non-finite geotransform."""


class CoordinateConversionError(Exception):
    """Base domain error for pixel/world and CRS conversion (GEO-0503)."""


class InvalidCoordinateError(CoordinateConversionError):
    """A coordinate or pixel index is NaN, infinite or otherwise unusable."""


class UnknownCrsError(CoordinateConversionError):
    """A CRS identifier cannot be resolved."""


class CrsTransformError(CoordinateConversionError):
    """The transformation between two CRS failed."""


class InvalidResolutionError(ValueError):
    """A ground resolution or resolution assessment is invalid for the operation."""


class WindowReadError(Exception):
    """Base domain error for COG/GeoTIFF window reads (GEO-0502)."""


class InvalidWindowError(WindowReadError):
    """The window is non-integer, negative, empty or outside the level grid."""


class WindowTooLargeError(WindowReadError):
    """The window exceeds the named sample budget (MAX_WINDOW_SAMPLES)."""


class InvalidOverviewLevelError(WindowReadError):
    """The requested overview level is outside the real TilePyramid."""


class CaptureValidationError(Exception):
    """Base domain error for a rejected geospatial capture (GEO-0506)."""


class InvalidCaptureCrsError(CaptureValidationError):
    """The capture CRS cannot be parsed."""


class MissingEpsgError(CaptureValidationError):
    """The capture policy requires an explicit EPSG code."""


class InvalidCaptureTransformError(CaptureValidationError):
    """The capture affine is non-finite, singular or inconsistent."""


class RotatedMapError(CaptureValidationError):
    """The grid requires rectification before capture."""


class AntimeridianError(CaptureValidationError):
    """The antimeridian strategy is missing or invalid."""


class PolarLatitudeError(CaptureValidationError):
    """The polar strategy is missing, invalid or requires rejection."""


class RoiTooLargeError(CaptureValidationError):
    """The requested ROI exceeds the pixel index or area budget."""


class RoiWithoutAreaError(CaptureValidationError):
    """The ROI is empty, non-finite, invalid or outside the raster."""


class InvalidPixelBudgetError(ValueError):
    """The pixel or band budget is invalid or cannot fit a patch."""


class InvalidPatchAspectRatioError(ValueError):
    """The requested aspect ratio is outside the supported range."""


class InvalidPatchAlignmentError(ValueError):
    """The alignment is invalid or incompatible with the grid."""


class InvalidPatchHeadroomError(ValueError):
    """The reserved budget fraction is outside [0, 1)."""


class TileAddressError(Exception):
    """Base error for XYZ tile addressing and tile matrix calculations."""


class InvalidTileZoomError(TileAddressError):
    """The zoom level is not an integer inside the supported range."""


class InvalidTileIndexError(TileAddressError):
    """The tile x/y is not an integer inside [0, 2^z)."""


class TileCoordinateOutOfRangeError(TileAddressError):
    """The lon/lat is non-finite or outside the WebMercator extent."""


class InvalidTileBboxError(TileAddressError):
    """The lon/lat bounding box is malformed, inverted or crosses the antimeridian."""


class TileLimitExceededError(TileAddressError):
    """The bounding box would cover more tiles than the declared ceiling."""


class OverlayAlphaError(Exception):
    """Base error for alpha overlay generation."""


class InvalidOverlayMaskError(OverlayAlphaError):
    """The mask or the patch is malformed or outside the supported size limits."""


class MaskDimensionMismatchError(OverlayAlphaError):
    """The mask size does not match the patch rows and columns."""


class InvalidFeatherError(OverlayAlphaError):
    """The feather is not an integer inside [0, MAX_FEATHER_PIXELS]."""


class AlphaLeakError(OverlayAlphaError):
    """A pixel outside the mask has alpha greater than zero."""


class TilePatchError(Exception):
    """Base error for patch extraction from tiled sources."""


class TilePatchPolicyDeniedError(TilePatchError):
    """The source policy did not explicitly allow the capabilities needed (fail-closed)."""


class InvalidTilePatchRoiError(TilePatchError):
    """The ROI, zoom or margin is malformed, crosses the antimeridian or exceeds the poles."""


class TilePatchBudgetExceededError(TilePatchError):
    """The patch or its tile set exceeds the sample or tile budget."""


class TileFetchError(TilePatchError):
    """A tile could not be fetched; no partial mosaic is ever returned."""


class UnexpectedTileFormatError(TilePatchError):
    """A fetched tile is not 256x256 uint8 with 3 or 4 bands."""


class MosaicError(Exception):
    """Base error for assembling or writing an offline mosaic."""


class MosaicPolicyDeniedError(MosaicError):
    """The source policy did not explicitly allow viewing and temporary caching."""


class MosaicTooLargeError(MosaicError):
    """The mosaic exceeds its tile or pixel budget."""


class MosaicIncompleteError(MosaicError):
    """At least one required tile is absent or expired."""

    def __init__(self, missing_count: int) -> None:
        self.missing_count = missing_count
        super().__init__(f"mosaic is missing {missing_count} cached tiles")


class InvalidTileError(MosaicError):
    """A cached tile failed integrity checks or decoding."""


class MosaicCacheReadError(MosaicError):
    """The cache could not be read."""


class MosaicWriteError(MosaicError):
    """The GeoTIFF could not be written."""


class OverlayTilingError(Exception):
    """Base error for cutting an RGBA overlay into XYZ tiles."""


class InvalidTilingOverlayError(OverlayTilingError):
    """The overlay raster or its bounds are malformed or outside the WebMercator extent."""


class OverlayTilingLimitExceededError(OverlayTilingError):
    """The overlay pixels or the tile count exceed the tiling ceiling."""


class InvalidOverlayTileError(OverlayTilingError):
    """A tile address, tile raster or tile payload is invalid."""


class OverlayTileStorageUnavailableError(OverlayTilingError):
    """The tile object store or the overlay tile index is unavailable."""


class OverlayTileConflictError(OverlayTilingError):
    """A tile key already holds different content; published tiles are immutable."""


class OverlayRenderError(ValueError):
    """Invalid parameters for rendering a raster overlay."""


class InvalidOverlayIdError(OverlayRenderError):
    """An overlay ID is not a canonical UUID."""


class InvalidOverlayOpacityError(OverlayRenderError):
    """An overlay opacity is not finite."""
