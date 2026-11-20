"""Structural validation and binding checks for the Model Manifest contract.

No loader, storage or workflow. The shared v2 manifest schema is reused by
$ref; fail-closed semantics are re-checked on top of the structural validation.
"""

import json
from pathlib import Path
from typing import Any

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.domain.model_manifest import (
    MOVING_TAGS,
    REQUIRED_DIMENSIONS,
    UNPROMOTED_MATURITY,
    ModelManifestView,
    is_execution_allowed,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0041_materializar_model_manifest_contract.json"


def load_registry() -> Any:
    """Registry with the shared manifest schema (reused, not redeclared)."""
    from referencing import Registry, Resource

    schema = json.loads((PUBLIC / "schemas" / "model-manifest.schema.json").read_text())
    registry: Any = Registry()
    return registry.with_resource(schema["$id"], Resource.from_contents(schema))


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def view_from_record(record: dict[str, Any]) -> ModelManifestView:
    """Project an already schema-valid record into the frozen domain value."""
    m = record["manifest"]
    return ModelManifestView(
        provider=m["provider"],
        model_id=m["model_id"],
        revision=m["revision"],
        checkpoint_hash=m["checkpoint_hash"],
        checkpoint_hash_attestation=m["checkpoint_hash_attestation"],
        runtime_revision=m["runtime_engine"]["revision"],
        capability_maturity=m["capability_maturity"],
        benchmark_status=m["benchmark"]["status"],
        promotion_eligible=m["benchmark"]["promotion_eligible"],
        execution_eligible=m["execution_eligible"],
    )


def validate_model_manifest_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce manifest semantics."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator(
        load_contract(), registry=load_registry(), format_checker=backend_format_checker()
    ).validate(record)
    manifest = record["manifest"]
    if manifest["revision"] in MOVING_TAGS:
        raise ValueError("revision must not be a moving tag")
    if set(manifest["benchmark"]["required_dimensions"]) != set(REQUIRED_DIMENSIONS):
        raise ValueError("benchmark must require all six dimensions")
    view = view_from_record(record)
    if view.execution_eligible != is_execution_allowed(view):
        raise ValueError("execution_eligible must equal verified hash and project benchmark")
    if view.benchmark_status != "PROJECT_VERIFIED" and (
        view.capability_maturity not in UNPROMOTED_MATURITY
    ):
        raise ValueError("backend stays EXPERIMENTAL until a project benchmark exists")
    upstream = manifest["upstream_model"]["official_modalities"]
    runtime = manifest["runtime_engine"]["input_modalities"]
    if "IMAGE" in upstream and "IMAGE" not in runtime and not manifest["limitations"]:
        raise ValueError("runtime/upstream modality gap must be declared as limitation")
