"""Structural validation and binding checks for the AI Backend persistence contract.

No workflow, storage, signing or dispatcher. The planner schema is never loaded:
PlannerResult.v1 is checked only as the nominal contract_ref.
"""

import json
import re
from pathlib import Path
from typing import Any

from contexts.ai.domain.ai_backend import (
    METHODS,
    PLANNER_CONTRACT_REF,
    AIBackendDescriptor,
    BackendIntegrity,
    MethodBinding,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0037_materializar_ai_backend_contract.json"
_SCHEMAS = ("ai-backend.schema.json", "ai-backend-invocation.schema.json")
_CAPABILITY_SCHEMA = "capability-registry.schema.json"


def backend_format_checker() -> Any:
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
    """Registry with the shared descriptor and wire schemas (reused, not redeclared)."""
    from referencing import Registry, Resource

    registry: Any = Registry()
    for name in (*_SCHEMAS, _CAPABILITY_SCHEMA):
        schema = json.loads((PUBLIC / "schemas" / name).read_text())
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
    return registry


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def descriptor_from_record(descriptor: dict[str, Any]) -> AIBackendDescriptor:
    """Project an already schema-valid descriptor into the frozen domain value."""
    contracts = descriptor["method_contracts"]
    integrity = descriptor["integrity"]
    return AIBackendDescriptor(
        backend_id=descriptor["backend_id"],
        adapter_version=descriptor["adapter_version"],
        backend_kind=descriptor.get("backend_kind", "MODEL"),
        supported_operations=tuple(descriptor.get("supported_operations", ())),
        supported_modalities=tuple(descriptor.get("supported_modalities", ())),
        bindings=tuple(
            MethodBinding(
                m,
                contracts[m]["side_effects"],
                contracts[m]["idempotency"],
                contracts[m]["timeout_key"],
            )
            for m in descriptor["interface_methods"]
        ),
        integrity=BackendIntegrity(
            integrity["descriptor_hash"],
            integrity["signature_required"],
            integrity["signature_ref"],
        ),
    )


def validate_persistence_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce binding equalities.

    Structural only: principal authorization and Artifact existence stay with the
    application and owning services.
    """
    from jsonschema import Draft202012Validator

    Draft202012Validator(
        load_contract(), registry=load_registry(), format_checker=backend_format_checker()
    ).validate(record)
    descriptor = record["descriptor"]
    invocation = record["invocation"]
    outbox = record["outbox"]
    lineage = record["lineage"]
    if lineage["planner_contract_ref"]["contract_ref"] != PLANNER_CONTRACT_REF:
        raise ValueError("planner must be referenced as PlannerResult.v1")
    expected = {
        "backend_id": descriptor["backend_id"],
        "adapter_version": descriptor["adapter_version"],
        "descriptor_hash": descriptor["integrity"]["descriptor_hash"],
        "tenant_id": invocation["tenant_id"],
        "correlation_id": invocation["correlation_id"],
    }
    if any(outbox[key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from descriptor/invocation")
    if (
        invocation["backend_id"] != descriptor["backend_id"]
        or invocation["adapter_version"] != descriptor["adapter_version"]
    ):
        raise ValueError("invocation does not target the descriptor")
    if lineage["source_request_id"] != invocation["request_id"]:
        raise ValueError("lineage differs from invocation")
    check_method_bindings(descriptor)
    if invocation["contract_version"] == "2.1.0":
        if descriptor["schema_version"] != "2.1.0":
            raise ValueError("v2.1 invocation requires a v2.1 model descriptor")
        if (
            "operation" in invocation
            and invocation["operation"] not in descriptor["supported_operations"]
        ):
            raise ValueError("invocation operation is not advertised by the descriptor")


def check_method_bindings(descriptor: dict[str, Any]) -> AIBackendDescriptor:
    """Check the declared interface and each binding's timeout."""
    methods = METHODS if descriptor.get("backend_kind", "MODEL") == "MODEL" else ()
    if descriptor["interface_methods"] != list(methods):
        raise ValueError("interface_methods differ from backend_kind")
    if descriptor["method_contracts"].keys() != set(methods):
        raise ValueError("method_contracts differ from backend_kind")
    projected = descriptor_from_record(descriptor)
    for binding in projected.bindings:
        if binding.timeout_key not in descriptor["timeout_profile"]:
            raise ValueError(f"timeout_key of {binding.method} not in timeout_profile")
    return projected


def validate_descriptor(descriptor: dict[str, Any]) -> AIBackendDescriptor:
    """Validate a standalone descriptor, including DATA declarations."""
    from jsonschema import Draft202012Validator

    schema = json.loads((PUBLIC / "schemas" / _SCHEMAS[0]).read_text())
    Draft202012Validator(schema, registry=load_registry()).validate(descriptor)
    return check_method_bindings(descriptor)
