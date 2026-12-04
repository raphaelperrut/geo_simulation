"""GEO-0701 selection and mask domain (Editing).

Selections arrive in map coordinates (EPSG:4326, lon/lat degrees). The patch grid
follows the GEO-0503/GEO-0506 design: explicit EPSG CRS, finite non-singular
north-up affine, pixel is an area (centre at +0.5). Rotated grids are refused.
No engine, no I/O: every violation is raised before any mask is allocated.
"""

import re
from dataclasses import dataclass
from math import isfinite

from contexts.editing.domain.errors import EditingError

MAX_MASK_SIDE = 4096
MAX_POLYGON_VERTICES = 4096
MIN_POLYGON_VERTICES = 3
MAX_BRUSH_POINTS = 10000
MIN_BRUSH_RADIUS = 1
MAX_BRUSH_RADIUS = 256
MAP_CRS = "EPSG:4326"

_EPSG = re.compile(r"EPSG:[1-9][0-9]{3,5}")

MapPoint = tuple[float, float]
Affine = tuple[float, float, float, float, float, float]


class SelectionError(EditingError):
    """A selection or mask invariant was violated."""


class InvalidSelectionCoordinateError(SelectionError):
    """A map coordinate is not finite, outside lon/lat range or crosses the antimeridian."""


class InvalidSelectionGeometryError(SelectionError):
    """Cardinality, radius or ring shape is invalid."""


class InvalidPatchGridError(SelectionError):
    """The patch grid is not an explicit, finite, non-singular north-up area grid."""


class MaskTooLargeError(SelectionError):
    """The mask would exceed the allowed width x height."""


class SelectionOutsidePatchError(SelectionError):
    """The selection does not touch the patch."""


class EmptySelectionError(SelectionError):
    """The selection touches the patch but covers no pixel centre."""


class SelectionCrsTransformError(SelectionError):
    """A coordinate could not be converted to the patch CRS."""


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _point(value: object) -> MapPoint:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise InvalidSelectionGeometryError("a map point needs exactly (lon, lat)")
    lon, lat = value
    if not (_is_number(lon) and _is_number(lat)):
        raise InvalidSelectionGeometryError("map coordinates must be numbers")
    lon, lat = float(lon), float(lat)
    if not (isfinite(lon) and isfinite(lat)):
        raise InvalidSelectionCoordinateError("map coordinates must be finite")
    if not -180.0 <= lon <= 180.0:
        raise InvalidSelectionCoordinateError("longitude must be within [-180, 180]")
    if not -90.0 < lat < 90.0:
        # The poles themselves are refused: projections diverge there.
        raise InvalidSelectionCoordinateError("latitude must be within (-90, 90)")
    return (lon, lat)


def _points(values: object, minimum: int, maximum: int) -> tuple[MapPoint, ...]:
    # Cardinality first, so an oversized input is never converted point by point.
    if not isinstance(values, (tuple, list)):
        raise InvalidSelectionGeometryError("points must be a sequence")
    if not minimum <= len(values) <= maximum:
        raise InvalidSelectionGeometryError(f"expected {minimum}..{maximum} points")
    points = tuple(_point(value) for value in values)
    lons = [lon for lon, _ in points]
    if max(lons) - min(lons) > 180.0:
        raise InvalidSelectionCoordinateError("selection must not cross the antimeridian")
    return points


@dataclass(frozen=True, slots=True)
class RectangleSelection:
    """Two opposite corners in map coordinates."""

    corner_a: MapPoint
    corner_b: MapPoint

    def __post_init__(self) -> None:
        a, b = _points((self.corner_a, self.corner_b), 2, 2)
        if a[0] == b[0] or a[1] == b[1]:
            raise InvalidSelectionGeometryError("rectangle must have non-zero width and height")
        object.__setattr__(self, "corner_a", a)
        object.__setattr__(self, "corner_b", b)

    @property
    def ring(self) -> tuple[MapPoint, ...]:
        (x0, y0), (x1, y1) = self.corner_a, self.corner_b
        return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


@dataclass(frozen=True, slots=True)
class PolygonSelection:
    """Open ring (the closing vertex is not repeated), 3..4096 vertices."""

    vertices: tuple[MapPoint, ...]

    def __post_init__(self) -> None:
        vertices = _points(self.vertices, MIN_POLYGON_VERTICES, MAX_POLYGON_VERTICES)
        if len(set(vertices)) != len(vertices):
            raise InvalidSelectionGeometryError("polygon vertices must be distinct")
        object.__setattr__(self, "vertices", vertices)


@dataclass(frozen=True, slots=True)
class BrushStroke:
    """Brush path in map coordinates with an integer radius in patch pixels."""

    points: tuple[MapPoint, ...]
    radius_px: int

    def __post_init__(self) -> None:
        if not isinstance(self.radius_px, int) or isinstance(self.radius_px, bool):
            raise InvalidSelectionGeometryError("brush radius must be an integer")
        if not MIN_BRUSH_RADIUS <= self.radius_px <= MAX_BRUSH_RADIUS:
            raise InvalidSelectionGeometryError(
                f"brush radius must be {MIN_BRUSH_RADIUS}..{MAX_BRUSH_RADIUS} pixels"
            )
        object.__setattr__(self, "points", _points(self.points, 1, MAX_BRUSH_POINTS))


@dataclass(frozen=True, slots=True)
class PatchGrid:
    """Patch grid: EPSG CRS, north-up affine x = a*col + c, y = e*row + f, pixel is area."""

    crs: str
    transform: Affine
    width: int
    height: int

    def __post_init__(self) -> None:
        if not isinstance(self.crs, str) or _EPSG.fullmatch(self.crs) is None:
            raise InvalidPatchGridError("patch CRS must be an explicit EPSG code")
        if not isinstance(self.transform, (tuple, list)) or len(self.transform) != 6:
            raise InvalidPatchGridError("affine transform needs exactly six coefficients")
        if not all(_is_number(v) and isfinite(v) for v in self.transform):
            raise InvalidPatchGridError("affine coefficients must be finite numbers")
        a, b, c, d, e, f = (float(v) for v in self.transform)
        if b != 0.0 or d != 0.0:
            raise InvalidPatchGridError("rotated or sheared grids are refused")
        if a <= 0.0 or e >= 0.0:
            raise InvalidPatchGridError("grid must be north-up and non-singular (a > 0, e < 0)")
        for size in (self.width, self.height):
            if not isinstance(size, int) or isinstance(size, bool) or size < 1:
                raise InvalidPatchGridError("grid dimensions must be positive integers")
        if self.width > MAX_MASK_SIDE or self.height > MAX_MASK_SIDE:
            raise MaskTooLargeError(f"mask is limited to {MAX_MASK_SIDE}x{MAX_MASK_SIDE}")
        object.__setattr__(self, "transform", (a, b, c, d, e, f))

    def to_raster(self, x: float, y: float) -> tuple[float, float]:
        """CRS coordinate -> continuous raster (col, row); pixel (i, j) spans [i, i+1)."""
        a, _, c, _, e, f = self.transform
        return ((x - c) / a, (y - f) / e)

    def pixel_center(self, col: int, row: int) -> tuple[float, float]:
        a, _, c, _, e, f = self.transform
        return (c + a * (col + 0.5), f + e * (row + 0.5))


@dataclass(frozen=True, slots=True)
class Mask:
    """Binary mask aligned to a patch: one byte (0/1) per pixel, row-major."""

    width: int
    height: int
    data: bytes

    def __post_init__(self) -> None:
        for size in (self.width, self.height):
            if not isinstance(size, int) or isinstance(size, bool) or size < 1:
                raise SelectionError("mask dimensions must be positive integers")
        if self.width > MAX_MASK_SIDE or self.height > MAX_MASK_SIDE:
            raise MaskTooLargeError(f"mask is limited to {MAX_MASK_SIDE}x{MAX_MASK_SIDE}")
        if not isinstance(self.data, bytes) or len(self.data) != self.width * self.height:
            raise SelectionError("mask data must have width*height bytes")
        if self.data.translate(None, b"\x00\x01"):
            raise SelectionError("mask must be binary")

    @property
    def count(self) -> int:
        return self.data.count(1)

    def is_set(self, col: int, row: int) -> bool:
        if not (0 <= col < self.width and 0 <= row < self.height):
            return False
        return self.data[row * self.width + col] == 1

    @property
    def bbox(self) -> tuple[int, int, int, int] | None:
        """(min_col, min_row, max_col, max_row) inclusive, or None when empty."""
        rows: list[int] = []
        min_col, max_col = self.width, -1
        for row in range(self.height):
            line = self.data[row * self.width : (row + 1) * self.width]
            first = line.find(1)
            if first < 0:
                continue
            rows.append(row)
            min_col = min(min_col, first)
            max_col = max(max_col, line.rfind(1))
        if not rows:
            return None
        return (min_col, rows[0], max_col, rows[-1])
