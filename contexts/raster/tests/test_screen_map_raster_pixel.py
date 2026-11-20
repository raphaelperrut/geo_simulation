"""FOUND-0030 conformance: screen-map-CRS-raster-pixel primitives and golden tests."""

import copy
import json
import math
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.raster.adapters.geospatial_reference import load_registry
from contexts.raster.adapters.screen_map_raster_pixel import (
    CONTRACT_NAME,
    chain_from_record,
    load_contract,
    validate_primitives_record,
)
from contexts.raster.domain.screen_map_raster_pixel import (
    PIXEL_IS_AREA,
    PIXEL_IS_POINT,
    AffineTransform,
    PixelGrid,
    ScreenViewport,
    TransformChain,
    lonlat_to_web_mercator,
    web_mercator_to_lonlat,
)

pytestmark = pytest.mark.geo
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
ROOT = Path(__file__).resolve().parents[3]
CONTRACT = load_contract()
SHARED_ID = "https://schemas.geosaas.local/v1/geospatial-reference.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0030.json")
    return record


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(CONTRACT, registry=load_registry())
    validator.validate(fixture())
    assert len(list(validator.iter_errors(load("examples/invalid/found-0030.json")))) >= 3
    with pytest.raises(ValidationError):
        validate_primitives_record(load("examples/invalid/found-0030.json"))
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["reference"] == {"$ref": SHARED_ID}
    assert "$defs" not in CONTRACT
    assert (ROOT / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_valid_record_and_golden_tests_pass() -> None:
    validate_primitives_record(fixture())


def test_known_projection_values() -> None:
    assert lonlat_to_web_mercator((180, 0))[0] == pytest.approx(20037508.342789244)
    assert lonlat_to_web_mercator((0, 45)) == pytest.approx((0.0, 5621521.486192066))
    for point in ((-46.4, -23.75), (120.5, 60.0), (0.0, 0.0)):
        assert web_mercator_to_lonlat(lonlat_to_web_mercator(point)) == pytest.approx(point)
    with pytest.raises(ValueError):
        lonlat_to_web_mercator((0, 89))


def test_screen_map_round_trip_and_axes() -> None:
    view = ScreenViewport(800, 600, (1000.0, 2000.0), 10.0)
    assert view.screen_to_map((400, 300)) == (1000.0, 2000.0)
    assert view.screen_to_map((0, 0)) == (1000.0 - 4000.0, 2000.0 + 3000.0)  # y grows downward
    for point in ((12.5, 33.25), (799.0, 599.0)):
        assert view.map_to_screen(view.screen_to_map(point)) == pytest.approx(point)
    with pytest.raises(ValueError):
        ScreenViewport(800, 600, (0, 0), 0)
    with pytest.raises(FrozenInstanceError):
        view.width_px = 1  # type: ignore[misc]


def test_affine_inverse_including_rotation() -> None:
    plain = AffineTransform(5, 0, 100000, 0, -5, 9000000)
    assert plain.apply(2, 3) == (100010, 8999985)
    rotated = AffineTransform(5, 0.5, 10, 0.25, -5, 20)
    assert rotated.invert(*rotated.apply(7.5, 3.25)) == pytest.approx((7.5, 3.25))
    with pytest.raises(ValueError, match="invertible"):
        AffineTransform(1, 2, 0, 2, 4, 0)
    with pytest.raises(ValueError):
        AffineTransform.from_sequence([1, 0, 0])


def test_pixel_is_area_vs_point() -> None:
    transform = AffineTransform(10, 0, 0, 0, -10, 100)
    area = PixelGrid("EPSG:31983", transform, 10, 10, PIXEL_IS_AREA)
    point = PixelGrid("EPSG:31983", transform, 10, 10, PIXEL_IS_POINT)
    assert area.crs_to_raster((5, 95)) == (0.5, 0.5)
    assert point.crs_to_raster((5, 95)) == (1.0, 1.0)
    assert area.raster_to_pixel(area.crs_to_raster((5, 95))) == (0, 0)
    assert area.pixel_center((0, 0)) == (5, 95)
    assert point.pixel_center((0, 0)) == (0.0, 100.0)
    for grid in (area, point):
        assert grid.raster_to_crs(grid.crs_to_raster((33.0, 41.0))) == pytest.approx((33.0, 41.0))
    assert not area.contains((10, 0)) and area.contains((9, 9)) and not area.contains((-1, 0))


def test_grid_rejects_display_crs_and_unexplicit_semantics() -> None:
    transform = AffineTransform(1, 0, 0, 0, -1, 0)
    with pytest.raises(ValueError, match="display CRS"):
        PixelGrid("EPSG:3857", transform, 1, 1, PIXEL_IS_AREA)
    with pytest.raises(ValueError, match="explicit"):
        PixelGrid("EPSG:4326", transform, 1, 1, "")
    with pytest.raises(ValueError):
        PixelGrid("EPSG:4326", transform, 0, 1, PIXEL_IS_AREA)


def test_missing_crs_rule_is_blocker() -> None:
    grid = PixelGrid("EPSG:31983", AffineTransform(1, 0, 0, 0, -1, 0), 1, 1, PIXEL_IS_AREA)
    with pytest.raises(ValueError, match="blocker"):
        TransformChain.build(ScreenViewport(10, 10, (0, 0), 1), grid)


def test_geometry_and_mask_share_one_chain() -> None:
    record = fixture()
    chain = chain_from_record(record)
    geometry = chain.screen_to_pixel((410, 290))
    mask = chain.screen_to_pixel((410, 290))
    assert geometry == mask == (258, 241)
    back = chain.pixel_to_screen(geometry)
    assert chain.screen_to_pixel(back) == geometry
    assert math.isclose(back[0], 410, abs_tol=1.5) and math.isclose(back[1], 290, abs_tol=1.5)
    record["geometry_mask"]["shared_transform"] = False
    with pytest.raises(ValidationError):
        validate_primitives_record(record)


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("map", "display_crs"), "EPSG:4326"),
        (("map", "axis_order"), "yx"),
        (("screen", "y_axis"), "UP"),
        (("screen", "origin"), "BOTTOM_LEFT"),
        (("pixel", "index_rule"), "ROUND"),
        (("geometry_mask", "shared_transform"), False),
    ],
)
def test_explicit_conventions_are_enforced(path: tuple[str, str], value: Any) -> None:
    record = fixture()
    record[path[0]][path[1]] = value
    with pytest.raises(ValidationError):
        validate_primitives_record(record)


@pytest.mark.parametrize("field", ["pixel", "screen", "map", "golden_tests", "transform_chain"])
def test_missing_section_fails(field: str) -> None:
    record = fixture()
    del record[field]
    with pytest.raises(ValidationError):
        validate_primitives_record(record)


@pytest.mark.parametrize(
    "field",
    ["partial_pixel_policy", "rotated_grid", "antimeridian_strategy", "polar_strategy"],
)
def test_missing_reference_rule_is_blocker(field: str) -> None:
    record = fixture()
    del record["reference"][field]
    with pytest.raises(ValueError, match="explicit rule missing"):
        validate_primitives_record(record)


def test_semantic_coherence_checks() -> None:
    record = fixture()
    record["pixel"]["semantics"] = "PIXEL_IS_POINT"
    with pytest.raises(ValueError, match="grid_alignment"):
        validate_primitives_record(record)
    record = fixture()
    record["reference"].update(crs="EPSG:3857")
    with pytest.raises(ValueError, match="display CRS"):
        validate_primitives_record(record)
    record = fixture()
    record["reference"]["bounds"][0] = 0
    with pytest.raises(ValueError, match="bounds"):
        validate_primitives_record(record)
    record = fixture()
    record["reference"]["resolution"] = [1, 1]
    with pytest.raises(ValueError, match="resolution"):
        validate_primitives_record(record)
    record = fixture()
    record["reference"]["rotated_grid"] = True
    with pytest.raises(ValueError, match="rotated"):
        validate_primitives_record(record)


def test_golden_mismatch_is_detected() -> None:
    for key, value in (("pixel", [0, 0]), ("raster", [1.0, 1.0]), ("crs", [0.0, 0.0])):
        record = copy.deepcopy(fixture())
        record["golden_tests"][0][key] = value
        with pytest.raises(ValueError, match="golden mismatch"):
            validate_primitives_record(record)
    record = fixture()
    record["golden_tests"][0]["in_grid"] = False
    with pytest.raises(ValueError, match="golden mismatch"):
        validate_primitives_record(record)


def test_point_semantics_shifts_pixel_index() -> None:
    record = fixture()
    area = chain_from_record(record)
    record["pixel"]["semantics"] = "PIXEL_IS_POINT"
    point = chain_from_record(record)
    assert area.screen_to_raster((410, 290))[0] + 0.5 == pytest.approx(
        point.screen_to_raster((410, 290))[0]
    )
