"""FOUND-0034 conformance: shared v2 vocabulary and AI persistence bindings."""

import copy
import hashlib
import json
from dataclasses import FrozenInstanceError, replace
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from referencing import Registry, Resource

from contexts.ai.adapters.prompt_bundle import (
    bundle_format_checker,
    load_bundle_yaml,
    validate_persistence_record,
)
from contexts.ai.domain.prompt_bundle import BUNDLE_EVENTS, PromptBundle

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NAME = "found_0034_materializar_prompt_bundle_contract.json"
SCHEMA = json.loads((PUBLIC / "schemas/prompt-bundle.schema.json").read_text())
CONTRACT = json.loads((PUBLIC / NAME).read_text())
REGISTRY = Registry().with_resource(SCHEMA["$id"], Resource.from_contents(SCHEMA))
VALIDATOR = Draft202012Validator(
    CONTRACT, registry=REGISTRY, format_checker=bundle_format_checker()
)
BUNDLE_VALIDATOR = Draft202012Validator(SCHEMA, format_checker=bundle_format_checker())


def fixture() -> dict[str, Any]:
    result: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0034.json").read_text())
    return result


def projection(record: dict[str, Any]) -> PromptBundle:
    b = record["bundle"]
    return PromptBundle(
        artifact_id=UUID(record["artifact"]["artifact_id"]),
        **{
            k: b[k]
            for k in ("prompt_bundle_id", "revision", "tenant_id", "organization_id", "project_id")
        },
        payload_hash=b["integrity"]["payload_hash"],
        compiler_id=b["provenance"]["compiler_id"],
        compiler_version=b["provenance"]["compiler_version"],
        **record["lineage"],
        correlation_id=b["provenance"]["correlation_id"],
        created_at=datetime.fromisoformat(b["created_at"]),
        storage_path=record["artifact"]["storage_path"],
    )


def test_persistence_contract_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    VALIDATOR.validate(fixture())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0034.json").read_text())
    assert len(list(VALIDATOR.iter_errors(invalid))) >= 2
    assert "$defs" not in CONTRACT
    assert CONTRACT["properties"]["bundle"] == {"$ref": SCHEMA["$id"]}
    assert (PUBLIC.parents[2] / "05-contracts" / NAME).read_bytes() == (PUBLIC / NAME).read_bytes()


def test_frozen_domain_binding() -> None:
    data = fixture()
    data["lineage"]["input_artifact_ids"] = tuple(data["lineage"]["input_artifact_ids"])
    bundle = projection(data)
    bundle.require_scope(bundle.tenant_id, bundle.organization_id, bundle.project_id)
    with pytest.raises(FrozenInstanceError):
        bundle.revision = 3  # type: ignore[misc]
    for scope in (
        ("other", bundle.organization_id, bundle.project_id),
        (bundle.tenant_id, "other", bundle.project_id),
        (bundle.tenant_id, bundle.organization_id, "other"),
    ):
        with pytest.raises(ValueError, match="scope"):
            bundle.require_scope(*scope)
    changes: dict[str, Any]
    for changes in (
        {"artifact_id": UUID(int=1)},
        {"created_at": datetime(2026, 1, 1)},
        {"revision": 0},
        {"payload_hash": "A" * 64},
        {"compiler_id": ""},
        {"input_artifact_ids": []},
        {"media_type": "text/plain"},
    ):
        with pytest.raises(ValueError):
            replace(bundle, **changes)
    for event in BUNDLE_EVENTS:
        assert replace(bundle, event_type=event).event_type == event


@pytest.mark.parametrize("field", ["artifact", "lineage", "outbox", "bundle"])
def test_missing_binding(field: str) -> None:
    data = fixture()
    del data[field]
    assert list(VALIDATOR.iter_errors(data))


def test_closed_fallback_policy() -> None:
    data = fixture()
    hints = data["bundle"]["routing_hints"]
    hints.update(allow_fallback=False, maximum_fallbacks=0, fallback_policy="NONE")
    VALIDATOR.validate(data)
    for change in ({"maximum_fallbacks": 1}, {"fallback_policy": "SAME_CAPABILITY"}):
        bad = copy.deepcopy(data)
        bad["bundle"]["routing_hints"].update(change)
        assert list(VALIDATOR.iter_errors(bad))


def test_slot_type_system_is_inherited() -> None:
    slot_schema = SCHEMA["$defs"]["slot"]
    types = slot_schema["properties"]["slot_type"]["enum"]
    assert len(types) == 16
    data = fixture()
    data["bundle"]["slots"][0]["slot_type"] = "FREE_TEXT_EXECUTABLE"
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    data["bundle"]["slots"][1]["value"] = "not-a-seed"
    data["bundle"]["slots"][1]["normalized_value"] = "not-a-seed"
    assert list(VALIDATOR.iter_errors(data))


@pytest.mark.parametrize(
    "source",
    [
        "a: &x 1",
        "a: *x",
        "a: !!str 1",
        "a: !custom x",
        "a: 1\na: 2",
        "a: {<<: {b: 1}}",
        "free planner text",
        "created_at: !!timestamp 2026-01-01",
        "a: 1e999",
    ],
)
def test_unsafe_yaml_rejected(source: str) -> None:
    with pytest.raises(ValueError):
        load_bundle_yaml(source)


def test_yaml_and_json_validate_same_contract() -> None:
    bundle = load_bundle_yaml((PUBLIC / "examples/yaml/prompt-bundle.yaml").read_text())
    BUNDLE_VALIDATOR.validate(bundle)
    assert bundle["schema_version"] == fixture()["bundle"]["schema_version"]
    assert load_bundle_yaml("date: 2026-01-01\nflag: on\nreal: true\nn: 1e2") == {
        "date": "2026-01-01",
        "flag": "on",
        "real": True,
        "n": 100.0,
    }
    with pytest.raises(Exception) as exc:
        BUNDLE_VALIDATOR.validate(load_bundle_yaml("kind: PROMPT_BUNDLE"))
    assert "required" in str(exc.value)


def test_golden_jcs_and_fixture_hashes() -> None:
    # Fixture-only constrained JCS oracle from Phase E, not a general canonicalizer:
    # ASCII keys and numbers with the same JSON representation in RFC8785.
    golden = json.loads(
        (PUBLIC / "examples/conformance/prompt-bundle-hash-vector.json").read_text()
    )
    canonical = json.dumps(
        golden["payload"],
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    assert canonical == golden["canonical_utf8"]
    assert hashlib.sha256(canonical.encode()).hexdigest() == golden["sha256"]
    for bundle in (
        fixture()["bundle"],
        load_bundle_yaml((PUBLIC / "examples/yaml/prompt-bundle.yaml").read_text()),
    ):
        payload = copy.deepcopy(bundle)
        payload["integrity"].pop("payload_hash")
        payload["integrity"].pop("signature", None)
        canonical = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        assert hashlib.sha256(canonical.encode()).hexdigest() == bundle["integrity"]["payload_hash"]


def test_prompt_plan_to_bundle_contract_boundary() -> None:
    # Static conformance projection; no production Template/Prompt Compiler is claimed.
    planner_schema = json.loads((PUBLIC / "schemas/planner-result.schema.json").read_text())
    planner = json.loads((PUBLIC / "examples/valid/planner-result.json").read_text())
    Draft202012Validator(planner_schema, format_checker=bundle_format_checker()).validate(planner)
    plan = planner["prompt_plan"]
    assert list(BUNDLE_VALIDATOR.iter_errors(plan))
    assert list(BUNDLE_VALIDATOR.iter_errors(plan["instruction"]))
    bundle = copy.deepcopy(fixture()["bundle"])
    bundle["prompts"]["user_prompt"] = plan["instruction"]
    bundle["prompts"]["internal_prompt"] = "\n".join(
        [plan["instruction"], *plan["positive_directives"]]
    )
    bundle["prompts"]["negative_prompt"] = "\n".join(plan["negative_directives"])
    BUNDLE_VALIDATOR.validate(bundle)
    assert bundle["provenance"]["compiler_version"]
    assert bundle["template_ref"]["template_hash"]


@pytest.mark.parametrize("field", ["tenant_id", "payload_hash", "correlation_id"])
def test_outbox_cannot_change_bundle_binding(field: str) -> None:
    data = fixture()
    validate_persistence_record(data)
    data["outbox"][field] = "0" * 64
    with pytest.raises(ValueError, match="outbox"):
        validate_persistence_record(data)


def test_lineage_cannot_change_request() -> None:
    data = fixture()
    data["lineage"]["source_request_id"] = "another_request"
    with pytest.raises(ValueError, match="lineage"):
        validate_persistence_record(data)


@pytest.mark.parametrize(
    "kind,value",
    [
        ("TEXT", 1),
        ("INTEGER", "1"),
        ("NUMBER", "1"),
        ("BOOLEAN", "false"),
        ("ENUM", 1),
        ("GEOMETRY", 1),
        ("MASK_ARTIFACT", {}),
        ("RASTER_ARTIFACT", []),
        ("VECTOR_ARTIFACT", False),
        ("REFERENCE_IMAGE_ARTIFACT", 1),
        ("CRS", 4326),
        ("COLOR", "red"),
        ("SEED", -1),
        ("DATETIME", "yesterday"),
        ("BBOX", [1, 2, 3]),
        ("JSON_OBJECT", "{}"),
    ],
)
def test_all_slot_types_reject_incompatible_values(kind: str, value: Any) -> None:
    data = fixture()
    slot = data["bundle"]["slots"][0]
    slot.update(slot_type=kind, value=value, normalized_value=value)
    assert list(VALIDATOR.iter_errors(data))
