"""GEO-0801@1.9: UserMaskBackend capability is valid for the registry and ADR-031 plans.

The manifest literal mirrors the Segmentation published record (no cross-context import).
"""

import copy
import json
from typing import Any

import pytest

from contexts.ai.adapters.capability_registry import (
    PUBLIC,
    capability_from_record,
)
from contexts.ai.adapters.execution_plan import compute_plan_hash, validate_execution_plan_record
from contexts.ai.domain.capability_registry import CapabilityQuery, filter_capabilities

pytestmark = pytest.mark.ai_conformance
MANIFEST: dict[str, Any] = {
    "schema_version": "1.1.0",
    "capability_manifest_id": "segmentation-user-mask-v1",
    "backend_id": "SegmentationBackend",
    "model_manifest_id": "no-model-user-mask",
    "supported_operations": ["mask.segment.v1"],
    "supported_modalities": ["RASTER", "MASK"],
    "supports_mask": True,
    "supports_scribble": False,
    "supports_reference_images": False,
    "maximum_pixels": 16777216,
    "required_vram_mb": 0,
    "supported_dtypes": ["runtime-defined"],
    "license_status": "APPROVED",
    "production_status": "EXPERIMENTAL",
    "quality_profile": "user-mask-passthrough-v1",
    "timeout_profile": "local-deterministic",
    "tenant_allowlist": [],  # empty on purpose (owner decision); schema intact
    "published_at": "2026-12-11T00:00:00Z",
}


def test_manifest_validates_against_registry_schema() -> None:
    from jsonschema import Draft202012Validator

    schema = json.loads((PUBLIC / "schemas" / "capability-registry.schema.json").read_text())
    Draft202012Validator(schema, format_checker=None).validate(MANIFEST)
    capability = capability_from_record(MANIFEST)
    assert capability.model_manifest_id == "no-model-user-mask"


def test_experimental_and_open_allowlist_is_intentional() -> None:
    capability = capability_from_record(MANIFEST)
    assert capability.tenant_allowlist == ()  # no model, no network; isolation is elsewhere

    def query(tenant: str, status: tuple[str, ...]) -> CapabilityQuery:
        return CapabilityQuery(
            "mask.segment.v1", tenant, ("APPROVED",), status, 0, 1, ("RASTER", "MASK")
        )

    # Tenant isolation does NOT come from the registry: the SegmentationService
    # ALLOWED_TENANTS (local, dev-local) and guard_edit/attestation enforce it server-side.
    for tenant in ("local", "dev-local", "other"):
        result = filter_capabilities([capability], query(tenant, ("EXPERIMENTAL",)))
        assert "TENANT_ALLOWLIST" not in str(result.excluded)
    # EXPERIMENTAL never enters productive routing, whatever the tenant.
    assert not filter_capabilities([capability], query("dev-local", ("PRODUCTION",))).selected


def test_valid_plan_with_mask_segment_is_accepted_without_adr_031_exception() -> None:
    record: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0040.json").read_text())
    record = copy.deepcopy(record)
    mask = next(o for o in record["operations"] if o["capability_id"] == "mask.segment.v1")
    mask["model_manifest_id"] = MANIFEST["model_manifest_id"]
    mask["required_vram_mb"] = MANIFEST["required_vram_mb"]
    record["plan"]["plan_hash"] = compute_plan_hash(record["plan"])
    validate_execution_plan_record(record)
    caps = [o["capability_id"] for o in record["operations"]]
    assert caps == ["image.plan.v1", "mask.segment.v1", "prompt.compile.v1", "image.edit.v1"]
    edit = record["operations"][-1]
    assert set(edit["input_artifact_kinds"]) == {"MASK_ARTIFACT", "PROMPT_BUNDLE"}
