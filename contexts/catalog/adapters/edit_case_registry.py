"""Structural validation of the Catalog public persistence contract (JSON Schema 2020-12)."""

import json
import re
from pathlib import Path
from typing import Any

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0035_materializar_edit_case_registry_contract_persistence.json"


def edit_case_format_checker() -> Any:
    """Enable RFC3339 checking even without jsonschema's optional format extras."""
    from datetime import datetime

    from jsonschema import FormatChecker  # type: ignore[import-untyped]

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


def validate_persistence_record(record: dict[str, Any]) -> None:
    """Validate the public contract locally and enforce equality of persistence bindings.

    This is structural validation, not principal authorization or Artifact existence
    verification. Those checks remain with the application and owning services.
    """
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    shared = json.loads((PUBLIC / "schemas/edit-case-registry.schema.json").read_text())
    contract = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    registry = Registry().with_resource(shared["$id"], Resource.from_contents(shared))
    Draft202012Validator(
        contract, registry=registry, format_checker=edit_case_format_checker()
    ).validate(record)
    case = record["edit_case"]
    event = record["outbox"]
    expected = {
        "edit_case_id": case["edit_case_id"],
        "edit_case_version": case["edit_case_version"],
        "state_revision": case["lifecycle"]["state_revision"],
        "content_hash": case["integrity"]["content_hash"],
    }
    if any(event[key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from Edit Case definition")
    lineage = record["lineage"]
    if (
        lineage["supersedes"] != case["lineage"]["supersedes"]
        or lineage["evidence_artifact_ids"] != case["workflow"]["evidence_artifact_ids"]
    ):
        raise ValueError("lineage differs from Edit Case definition")
    transition = event.get("transition")
    if transition is not None and transition["to"] != case["lifecycle"]["state"]:
        raise ValueError("outbox transition differs from Edit Case lifecycle state")
