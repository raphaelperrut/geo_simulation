"""Numeric tests for the GEO-0507 native resolution adapter."""

from math import inf, nan

import pytest

from contexts.raster.adapters.geo_0507_estimativa_de_resolucao_nativa import (
    pyproj_native_resolution,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidCoordinateError,
    UnknownCrsError,
)

pytestmark = pytest.mark.geo


@pytest.mark.parametrize("crs", ["EPSG:32723", "EPSG:3857", "EPSG:31983"])
def test_projected_resolution_uses_absolute_axis_coefficients_in_metres(crs: str) -> None:
    grid = GridSpec(crs, (12.0, 3.0, 500000.0, 4.0, -30.0, 7000000.0), 20, 10, True)

    resolution_x, resolution_y, is_geographic = pyproj_native_resolution(grid)

    assert (resolution_x, resolution_y) == (12.0, 30.0)
    assert is_geographic is False


# pyproj 3.8.0 Geod(ellps="WGS84").inv at longitude -47°, measuring one
# 0.01° pixel centred on each midpoint, with the other axis held fixed.
@pytest.mark.parametrize(
    ("origin_latitude", "expected_x", "expected_y"),
    [
        pytest.param(5.0, 1113.1949079333053, 1105.7427582441287, id="equator"),
        pytest.param(-55.0, 558.00001519347, 1114.1228745637075, id="60-degrees-south"),
    ],
)
def test_geographic_resolution_uses_grid_midpoint_latitude(
    origin_latitude: float, expected_x: float, expected_y: float
) -> None:
    grid = GridSpec("EPSG:4326", (0.01, 0.0, -48.0, 0.0, -0.01, origin_latitude), 200, 1000, False)

    resolution_x, resolution_y, is_geographic = pyproj_native_resolution(grid)

    assert (resolution_x, resolution_y) == pytest.approx((expected_x, expected_y), abs=1e-6)
    assert is_geographic is True


def test_unknown_crs_raises_domain_error_without_engine_details() -> None:
    grid = GridSpec("EPSG:999999", (12.0, 0.0, 0.0, 0.0, -30.0, 0.0), 20, 10, False)

    with pytest.raises(UnknownCrsError, match="^unknown CRS$"):
        pyproj_native_resolution(grid)


@pytest.mark.parametrize(
    ("pixel_x", "origin_x", "pixel_y"),
    [
        pytest.param(nan, 0.0, -30.0, id="nan-scale"),
        pytest.param(12.0, inf, -30.0, id="infinite-origin"),
        pytest.param(12.0, 0.0, -inf, id="negative-infinite-scale"),
    ],
)
def test_non_finite_transform_raises_domain_error_without_engine_details(
    pixel_x: float, origin_x: float, pixel_y: float
) -> None:
    grid = GridSpec("EPSG:32723", (pixel_x, 0.0, origin_x, 0.0, pixel_y, 0.0), 20, 10, False)

    with pytest.raises(InvalidCoordinateError, match="^affine coefficients must be finite$"):
        pyproj_native_resolution(grid)
