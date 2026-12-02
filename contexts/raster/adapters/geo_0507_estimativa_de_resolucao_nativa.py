"""Estimate native pixel sizes in metres with pyproj for GEO-0507."""

from math import isfinite

from pyproj import CRS
from pyproj.exceptions import CRSError, ProjError

from contexts.raster.domain.geospatial_reference import (
    CrsTransformError,
    GridSpec,
    InvalidCoordinateError,
    UnknownCrsError,
)
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform


def pyproj_native_resolution(grid: GridSpec) -> tuple[float, float, bool]:
    """Return the x and y pixel sizes in metres and whether the CRS is geographic."""
    if not all(isfinite(value) for value in grid.transform):
        raise InvalidCoordinateError("affine coefficients must be finite")

    try:
        affine = AffineTransform.from_sequence(grid.transform)
    except ValueError:
        raise InvalidCoordinateError("invalid affine transform") from None

    try:
        crs = CRS.from_user_input(grid.crs)
    except CRSError:
        raise UnknownCrsError("unknown CRS") from None

    pixel_x, pixel_y = abs(affine.a), abs(affine.e)
    if crs.is_projected:
        x_axis, y_axis = crs.axis_info[:2]
        return (
            pixel_x * x_axis.unit_conversion_factor,
            pixel_y * y_axis.unit_conversion_factor,
            False,
        )
    if not crs.is_geographic:
        raise CrsTransformError("native resolution requires a projected or geographic CRS")

    # The affine and Geod both use x/y order (longitude, latitude), even for EPSG:4326.
    # Measure one pixel centred on the grid midpoint, holding the other axis fixed.
    lon, lat = affine.apply(grid.width / 2, grid.height / 2)
    half_x, half_y = pixel_x / 2, pixel_y / 2
    try:
        geod = crs.get_geod()
        if geod is None:
            raise CrsTransformError("geographic CRS has no ellipsoid")
        _, _, resolution_x = geod.inv(lon - half_x, lat, lon + half_x, lat)
        _, _, resolution_y = geod.inv(lon, lat - half_y, lon, lat + half_y)
    except ProjError:
        raise CrsTransformError("geodesic pixel size calculation failed") from None
    if not (isfinite(resolution_x) and isfinite(resolution_y)):
        raise InvalidCoordinateError("geographic pixel extent is invalid")
    return (float(resolution_x), float(resolution_y), True)
