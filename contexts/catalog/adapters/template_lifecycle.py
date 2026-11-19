"""Structural validation of the Catalog Template Lifecycle persistence contract."""

import json
import re
from pathlib import Path
from typing import Any

from contexts.catalog.domain.template_lifecycle import is_valid_transition

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0036_materializar_template_lifecycle_contract_persistence.json"


def template_lifecycle_format_checker() -> Any:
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

    shared = json.loads((PUBLIC / "schemas/template-lifecycle.schema.json").read_text())
    contract = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    registry = Registry().with_resource(shared["$id"], Resource.from_contents(shared))
    Draft202012Validator(
        contract, registry=registry, format_checker=template_lifecycle_format_checker()
    ).validate(record)
    definition = record["template_lifecycle"]
    event = record["outbox"]
    expected = {
        "template_id": definition["template_id"],
        "template_version": definition["template_version"],
        "state": definition["state"],
        "state_revision": definition["state_revision"],
        "content_hash": record["artifact"]["content_hash"],
    }
    if any(event[key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from Template Lifecycle definition")
    if record["lineage"]["evidence_artifact_ids"] != definition["evidence_artifact_ids"]:
        raise ValueError("lineage differs from Template Lifecycle definition")
    previous = event.get("previous_state")
    if previous is not None and not is_valid_transition(previous, definition["state"]):
        raise ValueError("outbox transition differs from Template Lifecycle state machine")
