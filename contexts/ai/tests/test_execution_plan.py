"""FOUND-0040 conformance: Execution Plan contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.adapters.execution_plan import (
    CONTRACT_NAME,
    compute_plan_hash,
    load_contract,
    load_registry,
    validate_execution_plan_record,
    view_from_record,
)
from contexts.ai.domain.execution_plan import (
    REQUIRED_ORDER,
    OperationNode,
    replan_is_valid,
    topological_order,
)

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT = load_contract()
PLAN_ID = "https://schemas.geosaas.local/v1/execution-plan.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0040.json")
    return record


def rehash(record: dict[str, Any]) -> None:
    record["plan"]["plan_hash"] = compute_plan_hash(record["plan"])


def op(record: dict[str, Any], capability: str) -> dict[str, Any]:
    found: dict[str, Any] = next(
        b for b in record["operations"] if b["capability_id"] == capability
    )
    return found


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(
        CONTRACT, registry=load_registry(), format_checker=backend_format_checker()
    )
    validator.validate(fixture())
    invalid = load("examples/invalid/found-0040.json")
    assert len(list(validator.iter_errors(invalid))) >= 3
    with pytest.raises(ValidationError):
        validate_execution_plan_record(invalid)
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["plan"] == {"$ref": PLAN_ID}
    text = json.dumps(CONTRACT)
    assert '"operations_dag":' not in text and '"cancellation_policy":' not in text
    assert '"enum"' not in text  # shared enums are reused by $ref, never redeclared
    assert (PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_valid_record_and_frozen_domain() -> None:
    record = fixture()
    validate_execution_plan_record(record)
    view = view_from_record(record)
    assert [n.capability_id for n in view.nodes][-1] == "image.edit.v1"
    with pytest.raises(FrozenInstanceError):
        view.plan_hash = "x"  # type: ignore[misc]
    with pytest.raises(ValueError):
        OperationNode("op_self_0001", "image.plan.v1", ("op_self_0001",), (), "X", "q", 0)


def test_dag_is_acyclic_and_deterministic() -> None:
    view = view_from_record(fixture())
    assert topological_order(view.nodes) == topological_order(view.nodes)
    cyclic = fixture()
    cyclic["plan"]["operations_dag"][0]["depends_on"] = ["op_edit_0001"]
    rehash(cyclic)
    with pytest.raises(ValueError, match="acyclic"):
        validate_execution_plan_record(cyclic)
    unknown = fixture()
    unknown["plan"]["operations_dag"][1]["depends_on"] = ["op_ghost_0001"]
    rehash(unknown)
    with pytest.raises(ValueError, match="unknown"):
        validate_execution_plan_record(unknown)
    unbound = fixture()
    unbound["operations"].pop()
    with pytest.raises(ValueError, match="exactly"):
        validate_execution_plan_record(unbound)


def test_hash_and_immutability() -> None:
    record = fixture()
    assert record["plan"]["plan_hash"] == compute_plan_hash(record["plan"])
    tampered = copy.deepcopy(record)
    tampered["plan"]["retry_policy"]["maximum_attempts"] = 3
    with pytest.raises(ValueError, match="reproducible"):
        validate_execution_plan_record(tampered)
    for flag, value in (("mutates_existing_plan", True), ("new_hash_required", False)):
        bad = fixture()
        bad["replanning"][flag] = value
        with pytest.raises(ValidationError):
            validate_execution_plan_record(bad)


def test_replanning_creates_new_version_and_hash() -> None:
    old = fixture()
    new = copy.deepcopy(old)
    new["plan"]["plan_version"] = 2
    new["plan"]["retry_policy"]["maximum_attempts"] = 3
    rehash(new)
    validate_execution_plan_record(new)
    assert replan_is_valid(view_from_record(old), view_from_record(new))
    same_version = copy.deepcopy(new)
    same_version["plan"]["plan_version"] = 1
    assert not replan_is_valid(view_from_record(old), view_from_record(same_version))
    assert not replan_is_valid(view_from_record(old), view_from_record(old))


def test_required_capability_order() -> None:
    assert REQUIRED_ORDER == (
        "image.plan.v1",
        "mask.segment.v1",
        "prompt.compile.v1",
        "image.edit.v1",
    )
    skipped = fixture()
    skipped["plan"]["operations_dag"][3]["depends_on"] = ["op_mask_0001"]
    rehash(skipped)
    with pytest.raises(ValueError, match="must depend"):
        validate_execution_plan_record(skipped)
    swapped = fixture()
    swapped["plan"]["operations_dag"][1]["depends_on"] = ["op_compile_0001"]
    swapped["plan"]["operations_dag"][2]["depends_on"] = ["op_plan_0001"]
    rehash(swapped)
    with pytest.raises(ValueError, match="capability order"):
        validate_execution_plan_record(swapped)


def test_mask_plan_does_not_satisfy_mask_artifact() -> None:
    record = fixture()
    op(record, "mask.segment.v1")["output_artifact_kind"] = "MASK_PLAN"
    with pytest.raises(ValueError, match="Mask Artifact|not produced"):
        validate_execution_plan_record(record)
    edit_only = fixture()
    op(edit_only, "image.edit.v1")["input_artifact_kinds"] = ["PROMPT_BUNDLE"]
    with pytest.raises(ValueError, match="requires Mask Artifact"):
        validate_execution_plan_record(edit_only)


def test_visual_context_required_interrupts_construction() -> None:
    record = fixture()
    record["planner_result_ref"]["visual_context_required"] = True
    with pytest.raises(ValidationError):
        validate_execution_plan_record(record)
    assert fixture()["planner_result_ref"]["planner_result_hash"]


def test_quality_gate_does_not_call_router() -> None:
    record = fixture()
    record["quality_gates"]["calls_router"] = True
    with pytest.raises(ValidationError):
        validate_execution_plan_record(record)


def test_editor_bound_to_routing_and_prompt_bundle() -> None:
    record = fixture()
    del op(record, "image.edit.v1")["prompt_bundle_id"]
    with pytest.raises(ValueError, match="PromptBundle"):
        validate_execution_plan_record(record)
    foreign = fixture()
    op(foreign, "image.edit.v1")["routing_decision_id"] = "route_foreign_0001"
    with pytest.raises(ValueError, match="routing decision"):
        validate_execution_plan_record(foreign)


def test_tenant_scoping_and_no_model_names() -> None:
    assert fixture()["plan"]["tenant_id"]
    missing = fixture()
    del missing["plan"]["tenant_id"]
    with pytest.raises(ValidationError):
        validate_execution_plan_record(missing)
    root = Path(__file__).resolve().parents[1]
    for rel in ("domain/execution_plan.py", "adapters/execution_plan.py"):
        text = (root / rel).read_text().lower()
        assert not any(name in text for name in ("qwen", "kimi", "openai", "anthropic"))
    assert not any(n in json.dumps(fixture()).lower() for n in ("qwen", "kimi"))
