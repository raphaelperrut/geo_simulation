"""GEO-0503: pixel/world conversion and CRS transforms."""

import ast
import json
import math
from pathlib import Path

import pytest

from contexts.raster.adapters.geo_0503_conversao_pixel_coordenada import (
    pyproj_crs_transform_factory,
)
from contexts.raster.application import geo_0503_conversao_pixel_coordenada as application_module
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES,
    COORDINATE_ROUNDTRIP_TOLERANCE_METRES,
    PIXEL_OFFSET,
    Coordinate,
    convert_coordinate,
    pixel_to_world,
    roundtrip_coordinate,
    world_to_pixel,
)
from contexts.raster.domain.geospatial_reference import (
    CoordinateConversionError,
    CrsTransformError,
    GridSpec,
    InvalidCoordinateError,
    UnknownCrsError,
)

pytestmark = pytest.mark.geo

W, H = 10, 6
GRID = GridSpec("EPSG:32723", (30.0, 0.0, 500000.0, 0.0, -30.0, 7000000.0), W, H, False)


def test_constants() -> None:
    assert PIXEL_OFFSET == 0.5


def test_first_pixel_centre() -> None:
    assert pixel_to_world(GRID, (0, 0)) == (500015.0, 6999985.0)


def test_last_pixel_centre() -> None:
    assert pixel_to_world(GRID, (W - 1, H - 1)) == (500000.0 + 30 * 9.5, 7000000.0 - 30 * 5.5)


def test_corners_and_bounds() -> None:
    assert world_to_pixel(GRID, (500000.0, 7000000.0)) == (0, 0)
    assert world_to_pixel(GRID, (500000.0 + 30 * W - 1e-6, 7000000.0 - 30 * H + 1e-6)) == (
        W - 1,
        H - 1,
    )
    assert world_to_pixel(GRID, (500000.0 + 30 * W, 7000000.0 - 30 * H)) == (W, H)
    assert world_to_pixel(GRID, (499999.0, 7000001.0)) == (-1, -1)


@pytest.mark.parametrize("pixel", [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (4, 3)])
def test_pixel_roundtrip_exact(pixel: tuple[int, int]) -> None:
    assert world_to_pixel(GRID, pixel_to_world(GRID, pixel)) == pixel


@pytest.mark.parametrize(
    "world", [(500000.0, 7000000.0), (500123.4, 6999900.1), (500299.9, 6999820.1)]
)
def test_world_roundtrip_within_half_pixel(world: tuple[float, float]) -> None:
    x, y = pixel_to_world(GRID, world_to_pixel(GRID, world))
    assert abs(x - world[0]) <= 15.0
    assert abs(y - world[1]) <= 15.0


class _Shift:
    def __init__(self, dx: float, dy: float, fail: bool = False, out_inf: bool = False) -> None:
        self.dx, self.dy, self.fail, self.out_inf = dx, dy, fail, out_inf

    def transform(self, x: float, y: float) -> tuple[float, float]:
        if self.fail:
            raise RuntimeError("/secret/proj.db failure")
        return (math.inf, y) if self.out_inf else (x + self.dx, y + self.dy)


def _factory(**kwargs: bool) -> object:
    def make(source: str, target: str) -> _Shift:
        if "99999" in source or "99999" in target:
            raise UnknownCrsError("unknown CRS")
        sign = 1.0 if source < target else -1.0
        return _Shift(sign * 1.0, sign * 2.0, **kwargs)

    return make


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_non_finite_rejected(bad: float) -> None:
    with pytest.raises(InvalidCoordinateError):
        world_to_pixel(GRID, (bad, 0.0))
    with pytest.raises(InvalidCoordinateError):
        pixel_to_world(GRID, (bad, 0))  # type: ignore[arg-type]
    with pytest.raises(InvalidCoordinateError):
        convert_coordinate(_factory(), "A", "B", (0.0, bad))  # type: ignore[arg-type]


def test_rotated_grid_and_coefficient_tuple() -> None:
    grid = GridSpec(GRID.crs, (30.0, 4.0, 100.0, 6.0, -20.0, 200.0), W, H, True)
    pixel = (2, 1)
    world = (181.0, 185.0)
    assert pixel_to_world(grid, pixel) == world
    assert pixel_to_world(grid.transform, pixel) == world
    assert world_to_pixel(grid, world) == pixel


def test_fake_factory_roundtrip() -> None:
    assert convert_coordinate(_factory(), "A", "B", (1.0, 2.0)) == (2.0, 4.0)  # type: ignore[arg-type]
    out = roundtrip_coordinate(_factory(), "A", "B", (1.0, 2.0))  # type: ignore[arg-type]
    assert abs(out[0] - 1.0) <= COORDINATE_ROUNDTRIP_TOLERANCE_METRES
    assert abs(out[1] - 2.0) <= COORDINATE_ROUNDTRIP_TOLERANCE_METRES


def test_factory_failure_becomes_crs_transform_error() -> None:
    with pytest.raises(CrsTransformError) as info:
        convert_coordinate(_factory(fail=True), "A", "B", (1.0, 2.0))  # type: ignore[arg-type]
    assert "secret" not in str(info.value)
    assert info.value.__cause__ is None


def test_non_finite_port_output_is_transform_error() -> None:
    with pytest.raises(CrsTransformError):
        convert_coordinate(_factory(out_inf=True), "A", "B", (1.0, 2.0))  # type: ignore[arg-type]


@pytest.mark.parametrize("source", ["", "  ", "EPSG:99999"])
def test_invalid_crs(source: str) -> None:
    with pytest.raises(UnknownCrsError):
        convert_coordinate(_factory(), source, "EPSG:4326", (1.0, 2.0))  # type: ignore[arg-type]
    assert issubclass(UnknownCrsError, CoordinateConversionError)


def test_application_module_has_no_engine_imports() -> None:
    path = Path(application_module.__file__ or "")
    roots = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            roots |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    assert not roots & {"pyproj", "numpy", "rasterio"}


@pytest.fixture(scope="module")
def crs_reference_points() -> dict[str, dict[str, Coordinate]]:
    path = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0503/manifest.json"
    # Fixed x/y references generated with pyproj 3.8.0 and PROJ 9.8.1.
    manifest = json.loads(path.read_text(encoding="utf-8"))
    assert manifest["tolerance"] == {
        "degrees": COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES,
        "metres": COORDINATE_ROUNDTRIP_TOLERANCE_METRES,
    }
    return {
        point: {crs: (x, y) for crs, (x, y) in references.items()}
        for point, references in manifest["points"].items()
    }


@pytest.mark.parametrize("point", ["grid-origin", "central-pixel"])
@pytest.mark.parametrize(
    ("source_crs", "target_crs", "source_tolerance", "target_tolerance"),
    [
        (
            "EPSG:4326",
            "EPSG:3857",
            COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES,
            COORDINATE_ROUNDTRIP_TOLERANCE_METRES,
        ),
        *[
            (
                f"EPSG:{epsg}",
                "EPSG:4326",
                COORDINATE_ROUNDTRIP_TOLERANCE_METRES,
                COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES,
            )
            for epsg in (3857, 32723, 31983)
        ],
    ],
)
def test_pyproj_reference_and_roundtrip(
    crs_reference_points: dict[str, dict[str, Coordinate]],
    point: str,
    source_crs: str,
    target_crs: str,
    source_tolerance: float,
    target_tolerance: float,
) -> None:
    references = crs_reference_points[point]
    if source_crs == GRID.crs:
        world = GRID.transform[2], GRID.transform[5]
        if point == "central-pixel":
            world = pixel_to_world(GRID, (W // 2, H // 2))
        assert world == references[source_crs]
        # A comparison in metres distinguishes the two UTM CRSs at these points.
        sirgas = convert_coordinate(pyproj_crs_transform_factory, source_crs, "EPSG:31983", world)
        assert sirgas == pytest.approx(
            references["EPSG:31983"], abs=COORDINATE_ROUNDTRIP_TOLERANCE_METRES, rel=0
        )
    else:
        world = references[source_crs]

    forward = convert_coordinate(pyproj_crs_transform_factory, source_crs, target_crs, world)
    assert forward == pytest.approx(references[target_crs], abs=target_tolerance, rel=0)
    back = convert_coordinate(pyproj_crs_transform_factory, target_crs, source_crs, forward)
    assert back == pytest.approx(world, abs=source_tolerance, rel=0)


@pytest.mark.parametrize("bad_crs", ["EPSG:99999", "not-a-crs"])
@pytest.mark.parametrize("invalid_source", [True, False], ids=["source", "target"])
def test_pyproj_rejects_unknown_crs(bad_crs: str, invalid_source: bool) -> None:
    valid_crs = "EPSG:4326"
    source, target = (bad_crs, valid_crs) if invalid_source else (valid_crs, bad_crs)
    with pytest.raises(UnknownCrsError) as info:
        pyproj_crs_transform_factory(source, target)
    assert str(info.value) == "unknown CRS"
    assert info.value.__cause__ is None
    assert info.value.__context__ is None


def test_pyproj_transform_failure_raises_domain_error() -> None:
    transform = pyproj_crs_transform_factory("EPSG:4326", "EPSG:3857")
    with pytest.raises(CrsTransformError) as info:
        transform.transform(-45.0, -100.0)
    assert str(info.value) == "CRS transformation failed"
    assert info.value.__cause__ is None
    assert info.value.__context__ is None
