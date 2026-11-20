"""FOUND-0039 conformance: Routing contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.adapters.routing import (
    CONTRACT_NAME,
    compute_decision_hash,
    decision_from_record,
    load_contract,
    load_registry,
    validate_routing_record,
)
from contexts.ai.domain.routing import (
    EDITOR_PRECONDITIONS,
    STAGES,
    FallbackLimit,
    editor_eligible,
)

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT = load_contract()
ROUTING_ID = "https://schemas.geosaas.local/v1/routing.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0039.json")
    return record


def rehash(decision: dict[str, Any]) -> None:
    decision["decision_hash"] = compute_decision_hash(decision)


def fallen_back() -> dict[str, Any]:
    """Editor falls back from the primary to the second candidate, visibly."""
    record = fixture()
    adm = record["admissions"]["editor"]
    d = adm["decision"]
    d["selected_candidate"] = d["effective_backend_id"] = "backend_editor_02"
    d["backend_changed_by_fallback"] = True
    d["fallback_history"] = ["backend_editor_02"]
    adm["fallback_reason_codes"] = ["PRIMARY_UNHEALTHY"]
    rehash(d)
    return record


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(
        CONTRACT, registry=load_registry(), format_checker=backend_format_checker()
    )
    validator.validate(fixture())
    invalid = load("examples/invalid/found-0039.json")
    assert len(list(validator.iter_errors(invalid))) >= 2
    with pytest.raises(ValidationError):
        validate_routing_record(invalid)
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["$defs"]["stage_admission"]["properties"]["decision"] == {"$ref": ROUTING_ID}
    text = json.dumps(CONTRACT)
    assert '"candidate_order":' not in text and '"rejected_candidates":' not in text
    assert '"enum"' not in text  # shared enums are reused by $ref, never redeclared
    assert (PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_valid_record_and_frozen_domain() -> None:
    record = fixture()
    validate_routing_record(record)
    view = decision_from_record("editor", record["admissions"]["editor"])
    assert view.stage == "editor" and view.rejected_candidates[0].reason_codes
    with pytest.raises(FrozenInstanceError):
        view.selected_candidate = "other"  # type: ignore[misc]
    with pytest.raises(ValueError):
        FallbackLimit("pb_01HXYZ123456", 4)


def test_planner_segmenter_editor_admitted_separately() -> None:
    record = fixture()
    assert STAGES == ("planner", "segmenter", "editor")
    ops = {s: record["admissions"][s]["decision"]["operation"] for s in STAGES}
    assert len(set(ops.values())) == 3 and ops["editor"] == "image.edit.v1"
    ids = {record["admissions"][s]["decision"]["routing_decision_id"] for s in STAGES}
    assert len(ids) == 3
    missing = copy.deepcopy(record)
    del missing["admissions"]["segmenter"]
    with pytest.raises(ValidationError):
        validate_routing_record(missing)


@pytest.mark.parametrize("name", EDITOR_PRECONDITIONS)
def test_editor_requires_every_precondition(name: str) -> None:
    record = fixture()
    assert editor_eligible(record["editor_preconditions"])
    record["editor_preconditions"][name] = False
    assert not editor_eligible(record["editor_preconditions"])
    with pytest.raises(ValidationError):
        validate_routing_record(record)


def test_determinism_same_input_same_hash() -> None:
    d1, d2 = (
        fixture()["admissions"]["editor"]["decision"],
        copy.deepcopy(fixture()["admissions"]["editor"]["decision"]),
    )
    d2["routing_decision_id"], d2["created_at"] = "route_other_0002", "2030-01-01T00:00:00Z"
    assert compute_decision_hash(d1) == compute_decision_hash(d2) == d1["decision_hash"]
    d2["candidate_order"] = list(reversed(d2["candidate_order"]))
    assert compute_decision_hash(d2) != d1["decision_hash"]
    tampered = fixture()
    tampered["admissions"]["editor"]["decision"]["decision_hash"] = "b" * 64
    with pytest.raises(ValueError, match="reproducible"):
        validate_routing_record(tampered)


def test_rejected_candidates_and_selection_bindings() -> None:
    record = fixture()
    record["admissions"]["planner"]["decision"]["rejected_candidates"][0]["reason_codes"] = []
    rehash(record["admissions"]["planner"]["decision"])
    with pytest.raises(ValueError, match="without reason"):
        validate_routing_record(record)
    outside = fixture()
    d = outside["admissions"]["planner"]["decision"]
    d["selected_candidate"] = d["effective_backend_id"] = "backend_unknown_9"
    rehash(d)
    with pytest.raises(ValueError, match="candidate_order"):
        validate_routing_record(outside)
    skipped = fixture()
    d = skipped["admissions"]["editor"]["decision"]
    d["selected_candidate"] = d["effective_backend_id"] = "backend_editor_02"
    rehash(d)
    with pytest.raises(ValueError, match="without fallback flag"):
        validate_routing_record(skipped)


def test_fallback_visible_and_never_silent() -> None:
    record = fallen_back()
    validate_routing_record(record)
    adm = record["admissions"]["editor"]
    assert adm["decision"]["effective_backend_id"] == "backend_editor_02"
    assert adm["fallback_reason_codes"] and adm["decision"]["fallback_history"]
    silent = copy.deepcopy(record)
    del silent["admissions"]["editor"]["fallback_reason_codes"]
    with pytest.raises(ValueError, match="silent"):
        validate_routing_record(silent)
    no_history = copy.deepcopy(record)
    no_history["admissions"]["editor"]["decision"]["fallback_history"] = []
    rehash(no_history["admissions"]["editor"]["decision"])
    with pytest.raises(ValueError, match="history"):
        validate_routing_record(no_history)
    hidden = fixture()
    hidden["fallback_visibility"]["ui_shows_effective_backend"] = False
    with pytest.raises(ValidationError):
        validate_routing_record(hidden)


def test_fallback_limit_comes_from_prompt_bundle() -> None:
    record = fallen_back()
    record["prompt_bundle"]["maximum_fallbacks"] = 2
    with pytest.raises(ValueError, match="PromptBundle"):
        validate_routing_record(record)
    implicit = fixture()
    implicit["prompt_bundle"]["limit_source"] = "WORKER_CONFIG"
    with pytest.raises(ValidationError):
        validate_routing_record(implicit)
    over = fallen_back()
    d = over["admissions"]["editor"]["decision"]
    d["fallback_history"] = ["backend_editor_02", "backend_editor_02"]
    rehash(d)
    with pytest.raises(ValueError, match="exceeds"):
        validate_routing_record(over)
    denied = fallen_back()
    denied["admissions"]["editor"]["decision"]["allow_fallback"] = False
    rehash(denied["admissions"]["editor"]["decision"])
    with pytest.raises(ValueError, match="not allowed"):
        validate_routing_record(denied)


def test_experimental_never_replaces_production() -> None:
    record = fallen_back()
    record["admissions"]["editor"]["candidate_production_status"]["backend_editor_02"] = (
        "EXPERIMENTAL"
    )
    with pytest.raises(ValueError, match="experimental"):
        validate_routing_record(record)
    direct = fixture()
    status = direct["admissions"]["editor"]["candidate_production_status"]
    status["backend_editor_01"], status["backend_editor_02"] = "EXPERIMENTAL", "PRODUCTION"
    with pytest.raises(ValueError, match="experimental"):
        validate_routing_record(direct)


def test_tenant_isolation_and_no_model_names() -> None:
    record = fixture()
    d = record["admissions"]["segmenter"]["decision"]
    d["tenant_id"] = "ten_OTHER00001"
    rehash(d)
    with pytest.raises(ValueError, match="tenant"):
        validate_routing_record(record)
    root = Path(__file__).resolve().parents[1]
    for rel in ("domain/routing.py", "adapters/routing.py"):
        text = (root / rel).read_text().lower()
        assert not any(name in text for name in ("qwen", "kimi", "openai", "anthropic"))
