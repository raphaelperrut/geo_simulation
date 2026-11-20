"""Structural validation and binding checks for the Execution Plan contract.

No scheduler, storage or workflow. The shared execution-plan schema is reused
by $ref; plan_hash is recomputed deterministically and the DAG is checked.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.domain.execution_plan import (
    CAP_EDIT,
    CAP_MASK,
    EDIT_REQUIRED_INPUTS,
    MASK_ARTIFACT,
    REQUIRED_ORDER,
    ExecutionPlanView,
    OperationNode,
    topological_order,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0040_materializar_execution_plan_contract.json"
# The shared schema is owned by Processing and projected in 05-contracts (read-only here).
SHARED_SCHEMAS = PUBLIC.parents[2] / "05-contracts" / "schemas"


def load_registry() -> Any:
    """Registry with the shared execution-plan schema (reused, not redeclared)."""
    from referencing import Registry, Resource

    schema = json.loads((SHARED_SCHEMAS / "execution-plan.schema.json").read_text())
    registry: Any = Registry()
    return registry.with_resource(schema["$id"], Resource.from_contents(schema))


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def compute_plan_hash(plan: dict[str, Any]) -> str:
    """SHA-256 of the canonical plan without plan_hash/created_at.

    Same content yields the same hash; any replanning changes content and hash.
    """
    body = {k: v for k, v in plan.items() if k not in {"plan_hash", "created_at"}}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def view_from_record(record: dict[str, Any]) -> ExecutionPlanView:
    """Project an already schema-valid record into the frozen domain value."""
    plan = record["plan"]
    deps = {n["operation_id"]: tuple(n["depends_on"]) for n in plan["operations_dag"]}
    nodes = tuple(
        OperationNode(
            operation_id=b["operation_id"],
            capability_id=b["capability_id"],
            depends_on=deps[b["operation_id"]],
            input_artifact_kinds=tuple(b["input_artifact_kinds"]),
            output_artifact_kind=b["output_artifact_kind"],
            queue=b["queue"],
            required_vram_mb=b["required_vram_mb"],
        )
        for b in record["operations"]
    )
    return ExecutionPlanView(
        plan_id=plan["plan_id"],
        plan_version=plan["plan_version"],
        tenant_id=plan["tenant_id"],
        plan_hash=plan["plan_hash"],
        nodes=nodes,
    )


def validate_execution_plan_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce plan semantics (ADR-031/081)."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator(
        load_contract(), registry=load_registry(), format_checker=backend_format_checker()
    ).validate(record)
    plan = record["plan"]
    if plan["plan_hash"] != compute_plan_hash(plan):
        raise ValueError("plan_hash is not reproducible")
    dag_ids = [n["operation_id"] for n in plan["operations_dag"]]
    if sorted(dag_ids) != sorted(b["operation_id"] for b in record["operations"]):
        raise ValueError("operations must bind exactly the operations_dag nodes")
    view = view_from_record(record)
    order = topological_order(view.nodes)
    check_capability_order(view, order)
    check_artifact_inputs(view, order)
    check_references(record)


def check_capability_order(view: ExecutionPlanView, order: tuple[str, ...]) -> None:
    """plan -> mask -> compile -> edit must appear once each, in DAG-dependency order."""
    by_id = {n.operation_id: n for n in view.nodes}
    caps = [by_id[op].capability_id for op in order]
    if [c for c in caps if c in REQUIRED_ORDER] != list(REQUIRED_ORDER):
        raise ValueError("capability order must be plan, mask.segment, compile, image.edit")
    if len(caps) != len(set(caps)):
        raise ValueError("duplicate capability in the plan")
    by_cap = {n.capability_id: n for n in view.nodes}
    for earlier, later in zip(REQUIRED_ORDER, REQUIRED_ORDER[1:], strict=False):
        if by_cap[earlier].operation_id not in ancestors(view, by_cap[later].operation_id):
            raise ValueError(f"{later} must depend on {earlier}")


def ancestors(view: ExecutionPlanView, operation_id: str) -> set[str]:
    by_id = {n.operation_id: n for n in view.nodes}
    seen: set[str] = set()
    stack = list(by_id[operation_id].depends_on)
    while stack:
        current = stack.pop()
        if current not in seen:
            seen.add(current)
            stack.extend(by_id[current].depends_on)
    return seen


def check_artifact_inputs(view: ExecutionPlanView, order: tuple[str, ...]) -> None:
    """Every input kind must be produced by an ancestor; MaskPlan is not a Mask Artifact."""
    by_id = {n.operation_id: n for n in view.nodes}
    for op in order:
        node = by_id[op]
        available = {by_id[a].output_artifact_kind for a in ancestors(view, op)}
        missing = [k for k in node.input_artifact_kinds if k not in available]
        if missing:
            raise ValueError(f"{op}: input {missing[0]} not produced by an ancestor")
        if node.capability_id == CAP_EDIT and not set(EDIT_REQUIRED_INPUTS) <= set(
            node.input_artifact_kinds
        ):
            raise ValueError("image.edit.v1 requires Mask Artifact and PromptBundle inputs")
        if node.capability_id == CAP_MASK and node.output_artifact_kind != MASK_ARTIFACT:
            raise ValueError("mask.segment.v1 must produce a Mask Artifact")


def check_references(record: dict[str, Any]) -> None:
    """Routing decisions come from the plan; the editor is bound to routing and PromptBundle."""
    allowed = set(record["plan"]["routing_decisions"])
    for b in record["operations"]:
        if "routing_decision_id" in b and b["routing_decision_id"] not in allowed:
            raise ValueError("operation routing decision is not in the plan")
        if b["capability_id"] == CAP_EDIT and not (
            b.get("routing_decision_id") and b.get("prompt_bundle_id")
        ):
            raise ValueError("image.edit.v1 requires routing decision and PromptBundle")
