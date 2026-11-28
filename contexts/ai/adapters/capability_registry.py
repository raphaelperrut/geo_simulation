"""Structural validation and binding checks for the Capability Registry contracts.

No database, storage, routing or dispatcher. The shared capability-registry schema
is reused by $ref through a local referencing registry.
"""

import json
import re
from pathlib import Path
from typing import Any

from contexts.ai.domain.capability_registry import (
    MODALITIES,
    STABLE_OPERATIONS,
    Capability,
    CapabilityQuery,
    filter_capabilities,
    modalities_within_runtime,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0038_materializar_capability_registry.json"
PERSISTENCE_NAME = "found_0038_materializar_capability_registry_persistence.json"
SHARED_SCHEMA = "capability-registry.schema.json"


def capability_format_checker() -> Any:
    """Enable RFC3339 date-time checking without jsonschema's optional extras."""
    from datetime import datetime

    from jsonschema import FormatChecker

    checker = FormatChecker()

    def date_time(value: object) -> bool:
        if not isinstance(value, str):
            return True
        if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})",
            value,
        ):
            return False
        datetime.fromisoformat(value.upper())
        return True

    checker.checks("date-time", raises=ValueError)(date_time)
    return checker


def load_registry() -> Any:
    """Registry holding the shared capability schema (reused, not redeclared)."""
    from referencing import Registry, Resource

    schema = json.loads((PUBLIC / "schemas" / SHARED_SCHEMA).read_text())
    registry: Any = Registry()
    return registry.with_resource(schema["$id"], Resource.from_contents(schema))


def load_contract(name: str = CONTRACT_NAME) -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / name).read_text())
    return contract


def capability_from_record(record: dict[str, Any]) -> Capability:
    """Project an already schema-valid capability into the frozen domain value."""
    return Capability(
        capability_manifest_id=record["capability_manifest_id"],
        backend_id=record["backend_id"],
        model_manifest_id=record["model_manifest_id"],
        supported_operations=tuple(record["supported_operations"]),
        supported_modalities=tuple(record["supported_modalities"]),
        supports_mask=record["supports_mask"],
        supports_scribble=record["supports_scribble"],
        supports_reference_images=record["supports_reference_images"],
        maximum_pixels=record["maximum_pixels"],
        required_vram_mb=record["required_vram_mb"],
        supported_dtypes=tuple(record["supported_dtypes"]),
        license_status=record["license_status"],
        production_status=record["production_status"],
        quality_profile=record["quality_profile"],
        timeout_profile=record["timeout_profile"],
        published_at=record["published_at"],
        tenant_allowlist=tuple(record.get("tenant_allowlist", ())),
        cost_profile=record.get("cost_profile"),
    )


def query_from_record(query: dict[str, Any]) -> CapabilityQuery:
    return CapabilityQuery(
        operation=query["operation"],
        tenant_id=query["tenant_id"],
        license_status=tuple(query["license_status"]),
        production_status=tuple(query["production_status"]),
        required_vram_mb=query["required_vram_mb"],
        maximum_pixels=query["maximum_pixels"],
        supported_modalities=tuple(query["supported_modalities"]),
    )


def _validate(contract: dict[str, Any], record: dict[str, Any]) -> None:
    from jsonschema import Draft202012Validator

    Draft202012Validator(
        contract, registry=load_registry(), format_checker=capability_format_checker()
    ).validate(record)


def check_stable_operations() -> None:
    """Check the shared enums used to validate registry and backend records."""
    schema = json.loads((PUBLIC / "schemas" / SHARED_SCHEMA).read_text())
    for name, expected in (
        ("supported_operations", STABLE_OPERATIONS),
        ("supported_modalities", MODALITIES),
    ):
        if tuple(schema["properties"][name]["items"]["enum"]) != expected:
            raise ValueError(f"{name} enum differs from the domain")


def validate_registry_record(record: dict[str, Any]) -> None:
    """Validate the domain record, then enforce semantic checks.

    Structural only: principal authorization stays with application/services.
    """
    _validate(load_contract(), record)
    check_stable_operations()
    capabilities = [capability_from_record(c) for c in record["capabilities"]]
    ids = [c.capability_manifest_id for c in capabilities]
    if len(set(ids)) != len(ids):
        raise ValueError("capability_manifest_id must be unique")
    for capability in capabilities:
        if not modalities_within_runtime(capability, record["runtime_modalities"]):
            raise ValueError("published modalities must be a subset of runtime modalities")
    result = filter_capabilities(capabilities, query_from_record(record["query"]))
    selection = record["selection"]
    if list(result.selected) != selection["selected_capability_manifest_ids"]:
        raise ValueError("selection differs from the filter outcome")
    declared = [(e["capability_manifest_id"], tuple(e["reasons"])) for e in selection["excluded"]]
    if tuple(declared) != result.excluded:
        raise ValueError("excluded reasons differ from the filter outcome")


def validate_persistence_record(record: dict[str, Any]) -> None:
    """Validate the persistence binding, then enforce outbox/capability equalities."""
    _validate(load_contract(PERSISTENCE_NAME), record)
    check_stable_operations()
    capability = record["capability"]
    outbox = record["outbox"]
    expected = {
        "capability_manifest_id": capability["capability_manifest_id"],
        "backend_id": capability["backend_id"],
        "model_manifest_id": capability["model_manifest_id"],
        "production_status": capability["production_status"],
    }
    if any(outbox[key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from capability")
    capability_from_record(capability)
