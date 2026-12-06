"""GEO-0601: XYZ TileAddress and TileMatrixSet (WebMercator, EPSG:3857). Pure calculation."""

import math
from dataclasses import dataclass

from contexts.raster.domain.geospatial_reference import (
    InvalidTileBboxError,
    InvalidTileIndexError,
    InvalidTileZoomError,
    TileCoordinateOutOfRangeError,
    TileLimitExceededError,
)

TILE_SIZE = 256
TILE_CRS = "EPSG:3857"
EARTH_RADIUS_M = 6378137.0
ORIGIN_SHIFT_M = math.pi * EARTH_RADIUS_M  # half of the WebMercator world extent
MAX_LATITUDE = 85.0511287798066  # atan(sinh(pi)) in degrees
MAX_LONGITUDE = 180.0
# 2^24 tiles per axis (~1.2 cm/pixel at the equator) keeps every index exact in float64.
MAX_TILE_ZOOM = 24
MAX_TILES_PER_REQUEST = 4096


def _check_int(value: object) -> int:
    if type(value) is not int:
        raise InvalidTileIndexError("tile indices must be integers")
    return value


def _check_zoom(z: object) -> int:
    if type(z) is not int or not 0 <= z <= MAX_TILE_ZOOM:
        raise InvalidTileZoomError(f"zoom must be an integer in [0, {MAX_TILE_ZOOM}]")
    return z


def _check_lonlat(lon: float, lat: float) -> tuple[float, float]:
    if type(lon) not in (int, float) or type(lat) not in (int, float):
        raise TileCoordinateOutOfRangeError("lon/lat must be numbers")
    if not (math.isfinite(lon) and math.isfinite(lat)):
        raise TileCoordinateOutOfRangeError("lon/lat must be finite")
    if not -MAX_LONGITUDE <= lon <= MAX_LONGITUDE or not -MAX_LATITUDE <= lat <= MAX_LATITUDE:
        raise TileCoordinateOutOfRangeError("lon/lat outside the WebMercator extent")
    return float(lon), float(lat)


def _fraction_x(lon: float) -> float:
    return (lon + MAX_LONGITUDE) / 360.0


def _fraction_y(lat: float) -> float:
    return (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0


def _lat_from_fraction(fraction: float) -> float:
    return math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * fraction))))


def _grid_y(latitude: float, size: int) -> float:
    """Recover exact row edges when inverse projection rounds across a grid line."""
    row = _fraction_y(latitude) * size
    edge = round(row)
    return float(edge) if latitude == _lat_from_fraction(edge / size) else row


@dataclass(frozen=True)
class TileAddress:
    """XYZ tile: y grows downward from the north edge; 256 px; EPSG:3857."""

    z: int
    x: int
    y: int

    def __post_init__(self) -> None:
        z = _check_zoom(self.z)
        limit = 1 << z
        if not (0 <= _check_int(self.x) < limit and 0 <= _check_int(self.y) < limit):
            raise InvalidTileIndexError(f"x and y must be in [0, {limit}) at zoom {z}")

    def bounds_3857(self) -> tuple[float, float, float, float]:
        """(min_x, min_y, max_x, max_y) in metres."""
        size = 2.0 * ORIGIN_SHIFT_M / (1 << self.z)
        min_x = -ORIGIN_SHIFT_M + self.x * size
        max_y = ORIGIN_SHIFT_M - self.y * size
        return (min_x, max_y - size, min_x + size, max_y)

    def bounds_lonlat(self) -> tuple[float, float, float, float]:
        """(west, south, east, north) in degrees."""
        n = 1 << self.z
        return (
            self.x / n * 360.0 - MAX_LONGITUDE,
            _lat_from_fraction((self.y + 1) / n),
            (self.x + 1) / n * 360.0 - MAX_LONGITUDE,
            _lat_from_fraction(self.y / n),
        )

    @classmethod
    def from_lonlat(cls, lon: float, lat: float, z: int) -> "TileAddress":
        """Tile containing lon/lat. Shared edges belong to the east/south tile.

        The world's last edge (lon=180, lat=-MAX_LATITUDE) belongs to the last tile.
        Coordinates outside the WebMercator extent raise; nothing is clamped silently.
        """
        _check_zoom(z)
        lon, lat = _check_lonlat(lon, lat)
        n = 1 << z
        # MAX_LATITUDE is a rounded constant: float error at the pole edge is absorbed here.
        x = min(max(math.floor(_fraction_x(lon) * n), 0), n - 1)
        y = min(max(math.floor(_fraction_y(lat) * n), 0), n - 1)
        return cls(z, x, y)

    def parent(self) -> "TileAddress":
        if self.z == 0:
            raise InvalidTileZoomError("zoom 0 has no parent")
        return TileAddress(self.z - 1, self.x >> 1, self.y >> 1)

    def children(self) -> tuple["TileAddress", ...]:
        """Four children in order NW, NE, SW, SE."""
        if self.z >= MAX_TILE_ZOOM:
            raise InvalidTileZoomError(f"zoom {MAX_TILE_ZOOM} has no children")
        z, x, y = self.z + 1, self.x * 2, self.y * 2
        return (
            TileAddress(z, x, y),
            TileAddress(z, x + 1, y),
            TileAddress(z, x, y + 1),
            TileAddress(z, x + 1, y + 1),
        )


def _span(low: float, high: float, n: int) -> tuple[int, int]:
    """Inclusive index range of tiles intersecting [low, high] in tile units."""
    first = min(max(math.floor(low), 0), n - 1)
    # A max edge exactly on a tile boundary does not pull in the next tile.
    last = math.ceil(high) - 1 if high > low else first
    return first, min(max(last, first), n - 1)


@dataclass(frozen=True)
class TileMatrixSet:
    """XYZ WebMercator pyramid between min_zoom and max_zoom (inclusive)."""

    min_zoom: int
    max_zoom: int
    max_tiles: int = MAX_TILES_PER_REQUEST

    def __post_init__(self) -> None:
        _check_zoom(self.min_zoom)
        _check_zoom(self.max_zoom)
        if self.min_zoom > self.max_zoom:
            raise InvalidTileZoomError("min_zoom must not exceed max_zoom")
        if type(self.max_tiles) is not int or self.max_tiles < 1:
            raise TileLimitExceededError("max_tiles must be a positive integer")

    def zoom_levels(self) -> range:
        return range(self.min_zoom, self.max_zoom + 1)

    def resolution(self, z: int) -> float:
        """Metres per pixel at the given zoom level."""
        _check_zoom(z)
        if not self.min_zoom <= z <= self.max_zoom:
            raise InvalidTileZoomError("zoom outside the matrix set range")
        return 2.0 * ORIGIN_SHIFT_M / (TILE_SIZE * (1 << z))

    def tiles_for_bbox(
        self, west: float, south: float, east: float, north: float, z: int
    ) -> tuple[TileAddress, ...]:
        """Tiles covering a lon/lat bbox, row-major (north to south, west to east)."""
        self.resolution(z)
        west, south = _check_lonlat(west, south)
        east, north = _check_lonlat(east, north)
        if west > east or south > north:
            raise InvalidTileBboxError(
                "bbox must satisfy west <= east and south <= north (antimeridian unsupported)"
            )
        n = 1 << z
        x0, x1 = _span(_fraction_x(west) * n, _fraction_x(east) * n, n)
        y0, y1 = _span(_grid_y(north, n), _grid_y(south, n), n)
        count = (x1 - x0 + 1) * (y1 - y0 + 1)
        if count > self.max_tiles:
            raise TileLimitExceededError(f"bbox covers {count} tiles, limit is {self.max_tiles}")
        return tuple(TileAddress(z, x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1))
