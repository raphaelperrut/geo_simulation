"""GEO-0503: pixel <-> world coordinate conversion and CRS-to-CRS conversion.

Application layer: pure orchestration plus the CrsTransform port. The pyproj engine
lives in contexts/raster/adapters (architecture rule DEP003). Pixel is AREA: the
centre of pixel (col, row) is (col + 0.5, row + 0.5). CRS axes are always lon/lat (x/y).
"""

import math
from typing import Protocol

from contexts.raster.domain.geospatial_reference import (
    CoordinateConversionError,
    CrsTransformError,
    GridSpec,
    InvalidCoordinateError,
    UnknownCrsError,
)
from contexts.raster.domain.screen_map_raster_pixel import PIXEL_IS_AREA, AffineTransform

# PIXEL_IS_AREA (domain): a pixel is an area, so its centre is index + 0.5.
PIXEL_OFFSET = 0.5 if PIXEL_IS_AREA == "PIXEL_IS_AREA" else 0.0
# Provisional round-trip tolerances; measurement and final adjustment happen in part 2.
COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES = 1e-9
COORDINATE_ROUNDTRIP_TOLERANCE_METRES = 1e-2

Coordinate = tuple[float, float]
Pixel = tuple[int, int]


GridLike = GridSpec | tuple[float, ...] | list[float]


class CrsTransform(Protocol):
    """Port: transforms an (x, y) pair between two CRS.

    Convention is always_xy (x = lon/easting, y = lat/northing). Implementations
    raise only domain errors (never backend messages, paths or stacks).
    """

    def transform(self, x: float, y: float) -> Coordinate: ...


class CrsTransformFactory(Protocol):
    """Port: builds a CrsTransform for (source_crs, target_crs); raises UnknownCrsError."""

    def __call__(self, source_crs: str, target_crs: str) -> CrsTransform: ...


def _coefficients(grid: GridLike) -> tuple[float, ...] | list[float]:
    return grid.transform if isinstance(grid, GridSpec) else grid


def _require_finite(*values: float) -> None:
    for value in values:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise InvalidCoordinateError("coordinate must be a finite number")


def pixel_to_world(grid: GridLike, pixel: Pixel) -> Coordinate:
    """(col, row) index -> world coordinate of the pixel centre."""
    col, row = pixel
    _require_finite(col, row)
    transform = AffineTransform.from_sequence(_coefficients(grid))
    return transform.apply(col + PIXEL_OFFSET, row + PIXEL_OFFSET)


def world_to_pixel(grid: GridLike, world: Coordinate) -> Pixel:
    """World coordinate -> (col, row) index (floor of the continuous coordinate)."""
    x, y = world
    _require_finite(x, y)
    transform = AffineTransform.from_sequence(_coefficients(grid))
    col, row = transform.invert(x, y)
    _require_finite(col, row)
    return (math.floor(col), math.floor(row))


def _require_crs(*codes: str) -> None:
    for code in codes:
        if not isinstance(code, str) or not code.strip():
            raise UnknownCrsError("unknown CRS")


def convert_coordinate(
    factory: CrsTransformFactory, source_crs: str, target_crs: str, world: Coordinate
) -> Coordinate:
    """Convert a coordinate between CRS through the injected port; domain errors only."""
    x, y = world
    _require_finite(x, y)
    _require_crs(source_crs, target_crs)
    try:
        out_x, out_y = factory(source_crs, target_crs).transform(x, y)
    except CoordinateConversionError:
        raise
    except Exception:
        raise CrsTransformError("CRS transformation failed") from None
    try:
        _require_finite(out_x, out_y)
    except InvalidCoordinateError:
        raise CrsTransformError("CRS transformation failed") from None
    return (float(out_x), float(out_y))


def roundtrip_coordinate(
    factory: CrsTransformFactory, source_crs: str, target_crs: str, world: Coordinate
) -> Coordinate:
    """source -> target -> source, for round-trip tolerance checks."""
    forward = convert_coordinate(factory, source_crs, target_crs, world)
    return convert_coordinate(factory, target_crs, source_crs, forward)


__all__ = [
    "COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES",
    "COORDINATE_ROUNDTRIP_TOLERANCE_METRES",
    "PIXEL_OFFSET",
    "CrsTransform",
    "CrsTransformFactory",
    "convert_coordinate",
    "pixel_to_world",
    "roundtrip_coordinate",
    "world_to_pixel",
]
