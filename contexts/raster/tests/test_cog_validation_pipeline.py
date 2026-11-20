"""FOUND-0031 conformance: COG creation/validation/publication pipeline."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.raster.adapters.cog_validation_pipeline import (
    CONTRACT_NAME,
    load_contract,
    pipeline_from_record,
    validate_cog_record,
)
from contexts.raster.adapters.geospatial_reference import load_registry
from contexts.raster.domain.cog_validation_pipeline import (
    CogProfile,
    CompareAndSetPublication,
    StagingStage,
    StructuralValidation,
    WindowRead,
)

pytestmark = pytest.mark.geo
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
ROOT = Path(__file__).resolve().parents[3]
CONTRACT = load_contract()
SHARED_ID = "https://schemas.geosaas.local/v1/geospatial-reference.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = copy.deepcopy(load("examples/valid/found-0031.json"))
    return record


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(CONTRACT, registry=load_registry())
    validator.validate(fixture())
    assert len(list(validator.iter_errors(load("examples/invalid/found-0031.json")))) >= 5
    with pytest.raises(ValidationError):
        validate_cog_record(load("examples/invalid/found-0031.json"))
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["reference"] == {"$ref": SHARED_ID}
    assert "$defs" not in CONTRACT
    assert (ROOT / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_valid_record_passes_and_projects_pipeline() -> None:
    record = fixture()
    validate_cog_record(record)
    pipeline = pipeline_from_record(record)
    assert pipeline.publication.new_state == "AVAILABLE"
    assert pipeline.window.within(512, 512)
    with pytest.raises(FrozenInstanceError):
        pipeline.profile.compression = "LZW"  # type: ignore[misc]


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("artifact", "media_type"), "image/tiff"),
        (("artifact", "role"), "SOURCE"),
        (("profile", "tiled"), False),
        (("profile", "compression"), "JPEG2000"),
        (("profile", "layout"), "STRIPED"),
        (("lineage", "overwrites_source"), True),
        (("lineage", "relation"), "SUPERSEDES"),
        (("pipeline", "staging", "visible_to_consumers"), True),
        (("pipeline", "independent_check", "status"), "FAILED"),
        (("pipeline", "structural_validation", "status"), "FAILED"),
        (("pipeline", "window_read", "status"), "FAILED"),
        (("pipeline", "publication", "strategy"), "OVERWRITE"),
        (("pipeline", "stages"), ["STAGING", "COMPARE_AND_SET_PUBLISH"]),
    ],
)
def test_pipeline_rules_are_enforced(path: tuple[str, ...], value: Any) -> None:
    record = fixture()
    node = record
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    with pytest.raises(ValidationError):
        validate_cog_record(record)


def test_missing_geospatial_reference_is_blocker() -> None:
    record = fixture()
    del record["reference"]
    with pytest.raises(ValidationError):
        validate_cog_record(record)
    record = fixture()
    del record["reference"]["partial_pixel_policy"]
    with pytest.raises(ValueError, match="blocker"):
        validate_cog_record(record)


def test_semantic_checks_beyond_schema() -> None:
    record = fixture()
    record["profile"]["overview_levels"] = [2, 4]
    with pytest.raises(ValueError, match="overviews"):
        validate_cog_record(record)
    record = fixture()
    record["pipeline"]["window_read"]["window"] = [500, 500, 256, 256]
    with pytest.raises(ValueError, match="inside the grid"):
        validate_cog_record(record)
    record = fixture()
    record["reference"]["validation_status"] = "UNVALIDATED"
    with pytest.raises(ValueError, match="VALID"):
        validate_cog_record(record)
    record = fixture()
    record["reference"]["alpha_policy"] = "NONE"
    record["reference"]["bands"] = record["reference"]["bands"][:3]
    record["reference"]["nodata_policy"] = "VALIDITY_MASK"
    record["reference"]["validity_mask_artifact_id"] = None
    with pytest.raises(ValueError, match="VALIDITY_MASK"):
        validate_cog_record(record)
    record = fixture()
    record["pipeline"]["staging"]["content_sha256"] = record["lineage"]["source_content_sha256"]
    with pytest.raises(ValueError, match="distinct source"):
        validate_cog_record(record)
    record = fixture()
    record["pipeline"]["window_read"]["overview_level"] = 3
    with pytest.raises(ValueError, match="overview level"):
        validate_cog_record(record)


def test_domain_stage_invariants() -> None:
    with pytest.raises(ValueError, match="approved"):
        CogProfile((256, 256), "JPEG", (2,))
    with pytest.raises(ValueError, match="overviews"):
        CogProfile((256, 256), "ZSTD", ())
    with pytest.raises(ValueError, match="multiple of 16"):
        CogProfile((250, 256), "ZSTD", (2,))
    with pytest.raises(ValueError, match="not be visible"):
        StagingStage("k", "a" * 64, True)
    with pytest.raises(ValueError, match="mandatory"):
        StructuralValidation("PASSED", ("TILED",))
    with pytest.raises(ValueError, match="window"):
        WindowRead(-1, 0, 1, 1, 1, "PASSED")
    with pytest.raises(ValueError, match="compare-and-set"):
        CompareAndSetPublication("AVAILABLE", "AVAILABLE", 1, False)
    with pytest.raises(ValueError, match="never overwrites"):
        CompareAndSetPublication("STAGED_VALIDATED", "AVAILABLE", 1, True)
    with pytest.raises(ValueError, match="expected version"):
        CompareAndSetPublication("STAGED_VALIDATED", "AVAILABLE", 0, False)


def test_storage_context_untouched() -> None:
    assert not any(ROOT.glob("contexts/storage/**/*0031*"))
