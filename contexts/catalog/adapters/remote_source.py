"""Structural validation of the Catalog Remote Source persistence contract (2020-12).

Validation only: this adapter never performs HTTP or any egress; the Remote Source
Gateway is the single egress point and is not implemented in this issue.
"""

import json
from pathlib import Path
from typing import Any

from contexts.catalog.adapters.edit_case_registry import edit_case_format_checker

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0033_materializar_remote_source_gateway_contract.json"
SHARED_SCHEMA = "schemas/remote-source.schema.json"


def remote_source_validator() -> Any:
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
    URL fetch, workflow, storage or dispatcher.
    """
    remote_source_validator().validate(record)
    source = record["remote_source"]
    outbox = record["outbox"]
    if (outbox["remote_source_id"], outbox["policy_snapshot_id"]) != (
        source["remote_source_id"],
        source["policy_snapshot_id"],
    ):
        raise ValueError("outbox binding differs from Remote Source")
    tenant = record.get("tenant_id")
    if tenant is not None and tenant != source["tenant_id"]:
        raise ValueError("tenant binding differs from Remote Source")
    attestation = record.get("license_attestation")
    if (
        attestation is not None
        and attestation["policy_snapshot_id"] != source["policy_snapshot_id"]
    ):
        raise ValueError("attestation snapshot differs from Remote Source")
    data_source = record.get("data_source")
    if data_source is not None:
        if data_source["remote_source_id"] != source["remote_source_id"]:
            raise ValueError("data source binding differs from Remote Source")
        if attestation is not None and data_source["provider_id"] != attestation["provider_id"]:
            raise ValueError("data source provider differs from attestation")
