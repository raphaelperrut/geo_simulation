"""FOUND-0035 conformance: shared v2 vocabulary and Catalog persistence bindings."""

import copy
import json
from dataclasses import FrozenInstanceError, replace
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from referencing import Registry, Resource

from contexts.catalog.adapters.edit_case_registry import (
    CONTRACT_NAME,
    edit_case_format_checker,
    validate_persistence_record,
)
from contexts.catalog.domain.edit_case_registry import (
    ALLOWED_TRANSITIONS,
    EDIT_CASE_EVENTS,
    STATES,
    EditCaseRegistryEntry,
    is_valid_transition,
)

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
SCHEMA = json.loads((PUBLIC / "schemas/edit-case-registry.schema.json").read_text())
CONTRACT = json.loads((PUBLIC / CONTRACT_NAME).read_text())
REGISTRY = Registry().with_resource(SCHEMA["$id"], Resource.from_contents(SCHEMA))
VALIDATOR = Draft202012Validator(
    CONTRACT, registry=REGISTRY, format_checker=edit_case_format_checker()
)


def fixture() -> dict[str, Any]:
    result: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0035.json").read_text())
    return result


def projection(record: dict[str, Any]) -> EditCaseRegistryEntry:
    case, event = record["edit_case"], record["outbox"]
    return EditCaseRegistryEntry(
        artifact_id=UUID(record["artifact"]["artifact_id"]),
        edit_case_id=case["edit_case_id"],
        edit_case_version=case["edit_case_version"],
        state=case["lifecycle"]["state"],
        state_revision=case["lifecycle"]["state_revision"],
        content_hash=case["integrity"]["content_hash"],
        evidence_artifact_ids=tuple(record["lineage"]["evidence_artifact_ids"]),
        source_request_id=record["lineage"]["source_request_id"],
        correlation_id=event["correlation_id"],
        actor_id=event["actor_id"],
        created_at=datetime.fromisoformat(case["created_at"]),
        storage_path=record["artifact"]["storage_path"],
        tenant_id=event["tenant_id"],
    )


def test_persistence_contract_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    VALIDATOR.validate(fixture())
    validate_persistence_record(fixture())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0035.json").read_text())
    assert len(list(VALIDATOR.iter_errors(invalid))) >= 2
    assert "$defs" not in CONTRACT
    assert CONTRACT["properties"]["edit_case"] == {"$ref": SCHEMA["$id"]}
    projected = PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME
    assert projected.read_bytes() == (PUBLIC / CONTRACT_NAME).read_bytes()


def test_vocabulary_is_inherited_not_redeclared() -> None:
    assert set(SCHEMA["$defs"]["lifecycle"]["properties"]["state"]["enum"]) == STATES
    refs = json.dumps(CONTRACT)
    assert refs.count(SCHEMA["$id"]) >= 8
    assert "DRAFT" not in refs and "INPAINT" not in refs


def test_frozen_domain_binding() -> None:
    entry = projection(fixture())
    entry.require_scope(None)
    with pytest.raises(FrozenInstanceError):
        entry.state_revision = 9  # type: ignore[misc]
    with pytest.raises(ValueError, match="scope"):
        entry.require_scope("tenant_other")
    with pytest.raises(ValueError, match="scope"):
        replace(entry, tenant_id="tenant_a").require_scope("tenant_b")
    replace(entry, tenant_id="tenant_a").require_scope("tenant_a")
    changes: dict[str, Any]
    for changes in (
        {"artifact_id": UUID(int=1)},
        {"created_at": datetime(2026, 1, 1)},
        {"state_revision": 0},
        {"content_hash": "A" * 64},
        {"state": "PUBLISHED"},
        {"actor_id": ""},
        {"tenant_id": " "},
        {"evidence_artifact_ids": []},
        {"media_type": "text/plain"},
        {"event_type": "EditCaseDeleted"},
    ):
        with pytest.raises(ValueError):
            replace(entry, **changes)
    for event in EDIT_CASE_EVENTS:
        assert replace(entry, event_type=event).event_type == event


@pytest.mark.parametrize("field", ["artifact", "lineage", "outbox", "edit_case"])
def test_missing_binding(field: str) -> None:
    data = fixture()
    del data[field]
    assert list(VALIDATOR.iter_errors(data))


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [
        ("artifact", "artifact_type", "PROMPT_BUNDLE"),
        ("artifact", "artifact_id", "00000000-0000-4000-8000-000000000000"),
        ("outbox", "event_type", "EditCaseDeleted"),
        ("outbox", "content_hash", "A" * 64),
        ("outbox", "actor_id", "x"),
        ("outbox", "unexpected", True),
    ],
)
def test_invalid_binding_values(section: str, key: str, value: object) -> None:
    data = fixture()
    data[section][key] = value
    assert list(VALIDATOR.iter_errors(data))


def test_shared_lifecycle_rules_apply_through_ref() -> None:
    data = fixture()
    data["edit_case"]["lifecycle"]["state"] = "BLOCKED"
    assert list(VALIDATOR.iter_errors(data))  # blocked_reason required
    data["edit_case"]["lifecycle"]["blocked_reason"] = "license attestation revoked"
    VALIDATOR.validate(data)
    data["edit_case"]["lifecycle"]["state"] = "PUBLISHED"
    assert list(VALIDATOR.iter_errors(data))


def test_state_machine_matches_specification() -> None:
    assert is_valid_transition("DRAFT", "EXPERIMENTAL")
    assert is_valid_transition("APPROVED", "REVIEW")
    assert is_valid_transition("BLOCKED", "REVIEW")
    for state in STATES - {"RETIRED", "BLOCKED"}:
        assert is_valid_transition(state, "BLOCKED")
    for origin, destination in (
        ("DRAFT", "APPROVED"),
        ("RETIRED", "APPROVED"),
        ("RETIRED", "BLOCKED"),
        ("BLOCKED", "APPROVED"),
        ("APPROVED", "DRAFT"),
    ):
        assert not is_valid_transition(origin, destination)
    transition = SCHEMA["$defs"]["transition"]["properties"]
    for origin, destination in ALLOWED_TRANSITIONS:
        assert origin in transition["from"]["enum"]
        assert destination in transition["to"]["enum"]


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["outbox"].update(edit_case_id="other_edit_case_001"),
        lambda d: d["outbox"].update(edit_case_version="9.9.9"),
        lambda d: d["outbox"].update(state_revision=99),
        lambda d: d["outbox"].update(content_hash="b" * 64),
        lambda d: d["outbox"]["transition"].update(to="BLOCKED"),
        lambda d: d["lineage"].update(supersedes=None),
        lambda d: d["lineage"].update(evidence_artifact_ids=["artifact_other_0001"]),
    ],
)
def test_binding_equality_is_enforced(mutate: Any) -> None:
    data = copy.deepcopy(fixture())
    mutate(data)
    with pytest.raises(ValueError, match="differs"):
        validate_persistence_record(data)


def test_outbox_is_metadata_only() -> None:
    props = CONTRACT["properties"]["outbox"]["properties"]
    assert not {"edit_case", "definition", "payload", "prompt"} & set(props)
    assert CONTRACT["properties"]["outbox"]["additionalProperties"] is False


def test_tenant_is_optional_and_nullable() -> None:
    data = fixture()
    data["outbox"]["tenant_id"] = "tenant_acme_001"
    VALIDATOR.validate(data)
    del data["outbox"]["tenant_id"]
    VALIDATOR.validate(data)
    data["outbox"]["tenant_id"] = ""
    assert list(VALIDATOR.iter_errors(data))
