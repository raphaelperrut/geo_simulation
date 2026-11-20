"""Structural validation of the Catalog Provider Policy persistence contract (2020-12)."""

import json
from pathlib import Path
from typing import Any

from contexts.catalog.adapters.edit_case_registry import edit_case_format_checker

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0032_materializar_provider_policy_contract.json"
SHARED_SCHEMA = "schemas/provider-policy.schema.json"


def provider_policy_validator() -> Any:
    """Draft 2020-12 validator resolving the shared schema offline via its $id."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
    from referencing import Registry, Resource

    shared = json.loads((PUBLIC / SHARED_SCHEMA).read_text())
    contract = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    registry = Registry().with_resource(shared["$id"], Resource.from_contents(shared))
    return Draft202012Validator(
        contract, registry=registry, format_checker=edit_case_format_checker()
    )


def validate_persistence_record(record: dict[str, Any]) -> None:
    """Validate the public contract locally and enforce equality of persistence bindings.

    Structural validation only: no principal authorization, Artifact existence check,
    workflow, storage or dispatcher. Those remain with the application and owners.
    """
    provider_policy_validator().validate(record)
    policy = record["provider_policy"]
    expected = {
        "provider_policy_id": policy["provider_policy_id"],
        "provider_id": policy["provider_id"],
        "policy_version": policy["policy_version"],
    }
    if any(record["outbox"][key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from Provider Policy")
    attestation = record.get("license_attestation")
    if attestation is not None and any(
        attestation[key] != value for key, value in expected.items()
    ):
        raise ValueError("attestation binding differs from Provider Policy")
    source = record.get("data_source")
    if source is not None and source["provider_id"] != policy["provider_id"]:
        raise ValueError("data source provider differs from Provider Policy")
