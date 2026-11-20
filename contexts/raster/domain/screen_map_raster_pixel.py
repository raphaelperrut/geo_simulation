"""Screen-map-CRS-raster-pixel primitives (FOUND-0030, ADR-023, ADR-005).

Single place for the screen <-> map <-> CRS <-> raster <-> pixel conversions.
Geometry and mask share the same transforms. Nothing is inferred: axis order,
pixel semantics and grid come from explicit values; a missing rule is a blocker.
No runtime I/O.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

PIXEL_IS_AREA = "PIXEL_IS_AREA"
PIXEL_IS_POINT = "PIXEL_IS_POINT"
DISPLAY_CRS = "EPSG:3857"
GEOGRAPHIC_CRS = "EPSG:4326"
WEB_MERCATOR_RADIUS = 6378137.0
MAX_MERCATOR_LATITUDE = 85.0511287798066

Point = tuple[float, float]
CrsTransformer = Callable[[Point], Point]


def lonlat_to_web_mercator(point: Point) -> Point:
    """EPSG:4326 (lon, lat degrees) -> EPSG:3857 (x, y metres)."""
    lon, lat = point
    if abs(lat) > MAX_MERCATOR_LATITUDE:
        raise ValueError("latitude outside the EPSG:3857 domain")
    x = WEB_MERCATOR_RADIUS * math.radians(lon)
    y = WEB_MERCATOR_RADIUS * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return (x, y)


def web_mercator_to_lonlat(point: Point) -> Point:
    """EPSG:3857 (x, y metres) -> EPSG:4326 (lon, lat degrees)."""
    x, y = point
    lon = math.degrees(x / WEB_MERCATOR_RADIUS)
    lat = math.degrees(2 * math.atan(math.exp(y / WEB_MERCATOR_RADIUS)) - math.pi / 2)
    return (lon, lat)


@dataclass(frozen=True)
class AffineTransform:
    """GDAL-style affine: x = a*col + b*row + c ; y = d*col + e*row + f."""

    a: float
    b: float
    c: float
    d: float
    e: float
    f: float

    def __post_init__(self) -> None:
        if self.a * self.e - self.b * self.d == 0:
            raise ValueError("affine transform must be invertible")

    @classmethod
    def from_sequence(cls, values: "tuple[float, ...] | list[float]") -> "AffineTransform":
        if len(values) != 6:
            raise ValueError("affine transform needs exactly six coefficients")
        return cls(*(float(v) for v in values))

    def apply(self, col: float, row: float) -> Point:
        return (self.a * col + self.b * row + self.c, self.d * col + self.e * row + self.f)

    def invert(self, x: float, y: float) -> Point:
        det = self.a * self.e - self.b * self.d
        dx, dy = x - self.c, y - self.f
        return ((self.e * dx - self.b * dy) / det, (self.a * dy - self.d * dx) / det)


@dataclass(frozen=True)
class ScreenViewport:
    """Screen in CSS pixels: origin top-left, y grows down; map centred on the view."""

    width_px: int
    height_px: int
    center: Point
    resolution: float

    def __post_init__(self) -> None:
        if self.width_px < 1 or self.height_px < 1 or self.resolution <= 0:
            raise ValueError("viewport needs positive size and resolution")

    def screen_to_map(self, point: Point) -> Point:
        sx, sy = point
        return (
            self.center[0] + (sx - self.width_px / 2) * self.resolution,
            self.center[1] - (sy - self.height_px / 2) * self.resolution,
        )

    def map_to_screen(self, point: Point) -> Point:
        mx, my = point
        return (
            (mx - self.center[0]) / self.resolution + self.width_px / 2,
            (self.center[1] - my) / self.resolution + self.height_px / 2,
        )


@dataclass(frozen=True)
class PixelGrid:
    """Raster grid with explicit CRS, transform, size and pixel semantics."""

    crs: str
    transform: AffineTransform
    width: int
    height: int
    alignment: str

    def __post_init__(self) -> None:
        if self.width < 1 or self.height < 1:
            raise ValueError("grid dimensions must be positive")
        if self.alignment not in (PIXEL_IS_AREA, PIXEL_IS_POINT):
            raise ValueError("pixel semantics must be explicit")
        if self.crs == DISPLAY_CRS:
            raise ValueError("EPSG:3857 is a display CRS, not an analysis/storage CRS")

    @property
    def _offset(self) -> float:
        # PIXEL_IS_POINT: the transform maps integer (col, row) to the pixel centre.
        return 0.5 if self.alignment == PIXEL_IS_POINT else 0.0

    def crs_to_raster(self, point: Point) -> Point:
        """CRS coordinate -> continuous raster coordinate (col, row)."""
        col, row = self.transform.invert(*point)
        return (col + self._offset, row + self._offset)

    def raster_to_crs(self, point: Point) -> Point:
        return self.transform.apply(point[0] - self._offset, point[1] - self._offset)

    def raster_to_pixel(self, point: Point) -> tuple[int, int]:
        """Continuous raster coordinate -> pixel index (col, row); may be out of grid."""
        return (math.floor(point[0]), math.floor(point[1]))

    def contains(self, pixel: tuple[int, int]) -> bool:
        return 0 <= pixel[0] < self.width and 0 <= pixel[1] < self.height

    def pixel_center(self, pixel: tuple[int, int]) -> Point:
        """CRS coordinate of the pixel centre."""
        return self.raster_to_crs((pixel[0] + 0.5, pixel[1] + 0.5))


@dataclass(frozen=True)
class TransformChain:
    """Screen -> map (3857) -> grid CRS -> raster -> pixel, reused by geometry and mask."""

    viewport: ScreenViewport
    grid: PixelGrid
    map_to_crs: CrsTransformer
    crs_to_map: CrsTransformer

    @classmethod
    def build(cls, viewport: ScreenViewport, grid: PixelGrid) -> "TransformChain":
        if grid.crs == GEOGRAPHIC_CRS:
            return cls(viewport, grid, web_mercator_to_lonlat, lonlat_to_web_mercator)
        raise ValueError("no CRS transformation rule for " + grid.crs + " (blocker)")

    def screen_to_crs(self, point: Point) -> Point:
        return self.map_to_crs(self.viewport.screen_to_map(point))

    def screen_to_raster(self, point: Point) -> Point:
        return self.grid.crs_to_raster(self.screen_to_crs(point))

    def screen_to_pixel(self, point: Point) -> tuple[int, int]:
        return self.grid.raster_to_pixel(self.screen_to_raster(point))

    def pixel_to_screen(self, pixel: tuple[int, int]) -> Point:
        return self.viewport.map_to_screen(self.crs_to_map(self.grid.pixel_center(pixel)))
