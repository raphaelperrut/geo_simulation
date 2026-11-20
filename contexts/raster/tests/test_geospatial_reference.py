"""FOUND-0029 conformance: Geospatial Reference contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.raster.adapters.geospatial_reference import (
    CONTRACT_NAME,
    dataset_from_record,
    load_contract,
    load_registry,
    validate_geospatial_record,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    PatchSpec,
    TilePyramid,
    allowed_methods,
)

pytestmark = pytest.mark.geo
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
ROOT = Path(__file__).resolve().parents[3]
CONTRACT = load_contract()
SHARED_ID = "https://schemas.geosaas.local/v1/geospatial-reference.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0029.json")
    return record


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(CONTRACT, registry=load_registry())
    validator.validate(fixture())
    assert len(list(validator.iter_errors(load("examples/invalid/found-0029.json")))) >= 3
    with pytest.raises(ValidationError):
        validate_geospatial_record(load("examples/invalid/found-0029.json"))
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["reference"] == {"$ref": SHARED_ID}
    assert "$defs" not in CONTRACT and "enum" not in CONTRACT["properties"]["reference"]
    assert (ROOT / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()
    assert (ROOT / "05-contracts/schemas/geospatial-reference.schema.json").read_bytes() == (
        PUBLIC / "schemas/geospatial-reference.schema.json"
    ).read_bytes()


def test_valid_record_passes_and_builds_aggregate() -> None:
    record = fixture()
    validate_geospatial_record(record)
    dataset = dataset_from_record(record)
    assert dataset.grid.crs == "EPSG:31983"
    assert dataset.pyramid.levels == (2, 4, 8, 16)
    with pytest.raises(FrozenInstanceError):
        dataset.nodata_policy = "NONE"  # type: ignore[misc]


def test_api_is_geojson_wgs84_lon_lat() -> None:
    for key, value in (("coordinate_order", "LATITUDE_LONGITUDE"), ("crs", "EPSG:3857")):
        record = fixture()
        record["api"][key] = value
        with pytest.raises(ValidationError):
            validate_geospatial_record(record)


def test_storage_preserves_source_crs() -> None:
    record = fixture()
    record["storage"]["preserve_source_crs"] = False
    with pytest.raises(ValidationError):
        validate_geospatial_record(record)
    record = fixture()
    record["storage"]["crs_epsg"] = "EPSG:4326"
    with pytest.raises(ValueError, match="source CRS"):
        validate_geospatial_record(record)


@pytest.mark.parametrize(
    ("kind", "good", "bad"),
    [
        ("CATEGORICAL", "NEAREST", "BILINEAR"),
        ("MASK", "COVERAGE", "CUBIC"),
        ("CONTINUOUS", "CUBIC", "NEAREST"),
    ],
)
def test_resampling_by_data_kind(kind: str, good: str, bad: str) -> None:
    assert good in allowed_methods(kind) and bad not in allowed_methods(kind)
    record = fixture()
    record["reprojection"].update(data_kind=kind, method=good)
    validate_geospatial_record(record)
    record["reprojection"]["method"] = bad
    with pytest.raises(ValueError, match="resampling"):
        validate_geospatial_record(record)


def test_reprojection_and_measurement_require_declarations() -> None:
    for path in (("reprojection", "target_grid"), ("reprojection", "known_error")):
        record = fixture()
        del record[path[0]][path[1]]
        with pytest.raises(ValidationError):
            validate_geospatial_record(record)
    for key in ("area_unit", "distance_unit", "crs"):
        record = fixture()
        del record["measurement"][key]
        with pytest.raises(ValidationError):
            validate_geospatial_record(record)


def test_rotated_grid_never_north_up() -> None:
    record = fixture()
    record["reference"]["rotated_grid"] = True
    with pytest.raises(ValueError, match="rotated"):
        validate_geospatial_record(record)
    with pytest.raises(ValueError, match="rotated"):
        GridSpec("EPSG:31983", (5, 0.5, 0, 0, -5, 0), 1, 1, rotated=False)
    assert GridSpec("EPSG:31983", (5, 0.5, 0, 0, -5, 0), 1, 1, rotated=True).rotated


def test_nodata_mask_alpha_semantics_explicit() -> None:
    record = fixture()
    record["reference"]["validity_mask_artifact_id"] = None
    with pytest.raises(ValueError, match="VALIDITY_MASK"):
        validate_geospatial_record(record)
    record = fixture()
    record["reference"].update(nodata_policy="PER_BAND", nodata_values=[0])
    with pytest.raises(ValueError, match="PER_BAND"):
        validate_geospatial_record(record)
    record = fixture()
    record["reference"]["bands"] = record["reference"]["bands"][:3]
    with pytest.raises(ValueError, match="alpha"):
        validate_geospatial_record(record)
    for alpha in ("STRAIGHT", "PREMULTIPLIED"):
        record = fixture()
        record["reference"]["alpha_policy"] = alpha
        validate_geospatial_record(record)
    record = fixture()
    record["reference"]["alpha_policy"] = "UNDEFINED"
    with pytest.raises(ValidationError):
        validate_geospatial_record(record)


@pytest.mark.parametrize(
    "field",
    [
        "partial_pixel_policy",
        "rotated_grid",
        "antimeridian_strategy",
        "polar_strategy",
        "validation_status",
    ],
)
def test_missing_rule_is_blocker(field: str) -> None:
    record = fixture()
    del record["reference"][field]
    with pytest.raises(ValueError, match="explicit rule missing"):
        validate_geospatial_record(record)


def geographic(bounds: list[float], **over: str) -> dict[str, Any]:
    record = copy.deepcopy(fixture())
    ref = record["reference"]
    x0, y0, x1, y1 = bounds
    ref.update(
        crs="EPSG:4326",
        transform=[(x1 - x0) / 10, 0, x0, 0, -(y1 - y0) / 10, y1],
        width=10,
        height=10,
        bounds=bounds,
        resolution=[(x1 - x0) / 10, (y1 - y0) / 10],
        **over,
    )
    record["storage"]["crs_epsg"] = "EPSG:4326"
    return record


def test_antimeridian_and_polar_strategies() -> None:
    validate_geospatial_record(geographic([10, -20, 20, -10]))
    with pytest.raises(ValueError, match="antimeridian"):
        validate_geospatial_record(geographic([175, -20, 185, -10]))
    validate_geospatial_record(geographic([175, -20, 185, -10], antimeridian_strategy="SPLIT"))
    with pytest.raises(ValueError, match="polar"):
        validate_geospatial_record(geographic([10, 80, 20, 90]))
    validate_geospatial_record(geographic([10, 80, 20, 90], polar_strategy="REJECT"))


def test_bounds_and_resolution_match_transform() -> None:
    record = fixture()
    record["reference"]["bounds"][0] = 0
    with pytest.raises(ValueError, match="bounds"):
        validate_geospatial_record(record)
    record = fixture()
    record["reference"]["resolution"] = [10, 10]
    with pytest.raises(ValueError, match="resolution"):
        validate_geospatial_record(record)


def test_domain_values_are_frozen_and_validated() -> None:
    grid = GridSpec("EPSG:31983", (5, 0, 0, 0, -5, 0), 100, 100, rotated=False)
    assert PatchSpec(0, 0, 100, 100).within(grid)
    assert not PatchSpec(50, 0, 100, 100).within(grid)
    with pytest.raises(ValueError):
        PatchSpec(-1, 0, 1, 1)
    with pytest.raises(ValueError):
        TilePyramid((1, 2))
    with pytest.raises(ValueError):
        TilePyramid((2, 2))
    with pytest.raises(ValueError):
        GridSpec("EPSG:31983", (5, 0, 0, 0, -5, 0), 0, 1, rotated=False)
    with pytest.raises(FrozenInstanceError):
        grid.width = 1  # type: ignore[misc]
