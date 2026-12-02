"""GEO-0507: application orchestration with the real pyproj adapter."""

import ast
import math
from pathlib import Path

import pytest

from contexts.raster.adapters.geo_0507_estimativa_de_resolucao_nativa import (
    pyproj_native_resolution,
)
from contexts.raster.application import (
    geo_0507_estimativa_de_resolucao_nativa as application_module,
)
from contexts.raster.application.geo_0507_estimativa_de_resolucao_nativa import (
    RESOLUTION_COMPARISON_TOLERANCE,
    estimate_native_resolution,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidCoordinateError,
    InvalidResolutionError,
    UnknownCrsError,
)

pytestmark = pytest.mark.geo

TRANSFORM = (12.0, 3.0, 500000.0, 4.0, -30.0, 7000000.0)
PROJECTED = GridSpec("EPSG:32723", TRANSFORM, 20, 10, True)
GEOGRAPHIC_60S = GridSpec("EPSG:4326", (0.01, 0.0, -48.0, 0.0, -0.01, -55.0), 200, 1000, False)


def test_tolerance_constant() -> None:
    assert RESOLUTION_COMPARISON_TOLERANCE == 1e-6


@pytest.mark.parametrize("crs", ["EPSG:32723", "EPSG:3857", "EPSG:31983"])
@pytest.mark.parametrize(
    ("requested", "compatible"),
    [(30.0, True), (20.0, False), (40.0, True)],
    ids=["equal", "finer", "coarser"],
)
def test_projected_comparisons(crs: str, requested: float, compatible: bool) -> None:
    result = estimate_native_resolution(
        GridSpec(crs, TRANSFORM, 20, 10, True), requested, pyproj_native_resolution
    )

    assert (result.native_resolution_x, result.native_resolution_y) == (12.0, 30.0)
    assert result.native_resolution == 30.0  # coarsest axis
    assert result.requested_resolution == requested
    assert result.crs == crs
    assert result.is_geographic is False
    assert result.compatible is compatible
    assert (result.alert is None) is compatible


def test_structured_alert() -> None:
    result = estimate_native_resolution(PROJECTED, 20.0, pyproj_native_resolution)

    assert result.alert is not None
    assert result.alert.level == "WARNING"
    assert result.alert.requested_resolution == 20.0
    assert result.alert.native_resolution == 30.0
    assert result.alert.message.strip()


def test_tolerance_boundary() -> None:
    native = 30.0
    cut = native - native * RESOLUTION_COMPARISON_TOLERANCE

    at_cut = estimate_native_resolution(PROJECTED, cut, pyproj_native_resolution)
    below = estimate_native_resolution(
        PROJECTED, math.nextafter(cut, 0.0), pyproj_native_resolution
    )

    assert at_cut.compatible is True
    assert at_cut.alert is None
    assert below.compatible is False
    assert below.alert is not None


def test_geographic_crs_at_60_south() -> None:
    result = estimate_native_resolution(GEOGRAPHIC_60S, 2000.0, pyproj_native_resolution)

    assert result.is_geographic is True
    assert result.native_resolution == pytest.approx(1114.1228745637075, abs=1e-6)
    assert result.native_resolution_x == pytest.approx(558.00001519347, abs=1e-6)
    assert result.native_resolution_y == pytest.approx(1114.1228745637075, abs=1e-6)
    assert result.compatible is True

    finer = estimate_native_resolution(GEOGRAPHIC_60S, 1000.0, pyproj_native_resolution)
    assert finer.compatible is False
    assert finer.alert is not None


@pytest.mark.parametrize(
    "requested",
    [0, 0.0, -1.0, math.nan, math.inf, -math.inf, True, False, "30", None],
)
def test_invalid_requested_resolution(requested: object) -> None:
    with pytest.raises(InvalidResolutionError):
        estimate_native_resolution(PROJECTED, requested, pyproj_native_resolution)  # type: ignore[arg-type]


def test_unknown_crs_propagates_domain_error_without_cause() -> None:
    grid = GridSpec("EPSG:999999", TRANSFORM, 20, 10, True)

    with pytest.raises(UnknownCrsError) as info:
        estimate_native_resolution(grid, 30.0, pyproj_native_resolution)

    assert info.value.__cause__ is None


def test_non_finite_transform_propagates_domain_error_without_cause() -> None:
    grid = GridSpec("EPSG:32723", (math.nan, 0.0, 0.0, 0.0, -30.0, 0.0), 20, 10, False)

    with pytest.raises(InvalidCoordinateError) as info:
        estimate_native_resolution(grid, 30.0, pyproj_native_resolution)

    assert info.value.__cause__ is None


def test_application_does_not_import_engines() -> None:
    tree = ast.parse(Path(application_module.__file__ or "").read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])

    assert imported.isdisjoint({"pyproj", "numpy", "rasterio"})
