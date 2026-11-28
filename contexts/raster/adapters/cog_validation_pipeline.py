"""Structural validation for the FOUND-0031 COG pipeline contract.

The shared v1 schema is reused by $ref; ADR-022 semantics are re-checked on top
of the structural validation. A missing rule is a blocker. No runtime, storage or workflow.
"""

import json
from pathlib import Path
from typing import Any

from contexts.raster.adapters.geospatial_reference import EXPLICIT_FIELDS, load_registry
from contexts.raster.domain.cog_validation_pipeline import (
    COG_MEDIA_TYPE,
    STAGES,
    CogPipeline,
    CogProfile,
    CompareAndSetPublication,
    StagingStage,
    StructuralValidation,
    WindowRead,
)
from contexts.raster.domain.geospatial_reference import GridSpec

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0031_definir_pipeline_de_validacao_cog.json"


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def pipeline_from_record(record: dict[str, Any]) -> CogPipeline:
    """Project a schema-valid record into the frozen pipeline value."""
    prof, pipe, lin = record["profile"], record["pipeline"], record["lineage"]
    stg, win = pipe["staging"], pipe["window_read"]
    return CogPipeline(
        profile=CogProfile(
            tuple(prof["block_size"]), prof["compression"], tuple(prof["overview_levels"])
        ),
        staging=StagingStage(
            stg["staging_key"], stg["content_sha256"], stg["visible_to_consumers"]
        ),
        structural=StructuralValidation(
            pipe["structural_validation"]["status"], tuple(pipe["structural_validation"]["checks"])
        ),
        window=WindowRead(  # type: ignore[call-arg]
            *win["window"], win["overview_level"], win["status"]
        ),
        independent_status=pipe["independent_check"]["status"],
        publication=CompareAndSetPublication(
            pipe["publication"]["expected_state"],
            pipe["publication"]["new_state"],
            pipe["publication"]["expected_version"],
            lin["overwrites_source"],
        ),
        source_artifact_id=lin["source_artifact_id"],
        source_content_sha256=lin["source_content_sha256"],
    )


def validate_cog_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce ADR-022 semantics."""
    from jsonschema import Draft202012Validator

    Draft202012Validator(load_contract(), registry=load_registry()).validate(record)
    ref = record["reference"]
    missing = [f for f in EXPLICIT_FIELDS if f not in ref]
    if missing:
        raise ValueError("explicit rule missing (publication blocker): " + ", ".join(missing))
    GridSpec(ref["crs"], tuple(ref["transform"]), ref["width"], ref["height"], ref["rotated_grid"])
    if record["artifact"]["media_type"] != COG_MEDIA_TYPE:
        raise ValueError("COG media type is canonical")
    if tuple(record["pipeline"]["stages"]) != STAGES:
        raise ValueError("pipeline stages must run in order, none skipped")
    if record["profile"]["overview_levels"] != ref.get("overview_levels"):
        raise ValueError("profile overviews must match the geospatial reference")
    if ref["validation_status"] != "VALID":
        raise ValueError("published COG reference must be VALID")
    if ref["nodata_policy"] == "PER_BAND" and len(ref.get("nodata_values", [])) != len(
        ref["bands"]
    ):
        raise ValueError("PER_BAND nodata requires one value per band")
    if ref["nodata_policy"] == "VALIDITY_MASK" and not ref.get("validity_mask_artifact_id"):
        raise ValueError("VALIDITY_MASK requires validity_mask_artifact_id")
    if ref["alpha_policy"] != "NONE" and not any(b["role"] == "alpha" for b in ref["bands"]):
        raise ValueError("alpha policy requires an alpha band")
    pipeline = pipeline_from_record(record)
    if not pipeline.window.within(ref["width"], ref["height"]):
        raise ValueError("window read must be inside the grid")
