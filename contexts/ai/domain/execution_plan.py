"""Execution Plan Contract domain: frozen values for an immutable, acyclic plan.

Model-agnostic: operations are capabilities; no backend, model or provider type
is imported. A MaskPlan is not an artifact and never satisfies a Mask Artifact input.
"""

from dataclasses import dataclass

CAP_PLAN = "image.plan.v1"
CAP_MASK = "mask.segment.v1"
CAP_COMPILE = "prompt.compile.v1"
CAP_EDIT = "image.edit.v1"
# ADR-081 order: interpret/plan -> mask -> compile PromptPlan -> admit/execute edit.
REQUIRED_ORDER = (CAP_PLAN, CAP_MASK, CAP_COMPILE, CAP_EDIT)
PLANNER_RESULT = "PLANNER_RESULT"
MASK_ARTIFACT = "MASK_ARTIFACT"
MASK_PLAN = "MASK_PLAN"
PROMPT_BUNDLE = "PROMPT_BUNDLE"
EDIT_REQUIRED_INPUTS = (MASK_ARTIFACT, PROMPT_BUNDLE)


@dataclass(frozen=True)
class OperationNode:
    """One immutable DAG node bound to a capability."""

    operation_id: str
    capability_id: str
    depends_on: tuple[str, ...]
    input_artifact_kinds: tuple[str, ...]
    output_artifact_kind: str
    queue: str
    required_vram_mb: int

    def __post_init__(self) -> None:
        if self.operation_id in self.depends_on:
            raise ValueError("operation cannot depend on itself")
        if self.required_vram_mb < 0:
            raise ValueError("required_vram_mb must be non-negative")


@dataclass(frozen=True)
class ExecutionPlanView:
    """Immutable projection of the plan: identity, version, hash and ordered nodes."""

    plan_id: str
    plan_version: int
    tenant_id: str
    plan_hash: str
    nodes: tuple[OperationNode, ...]

    def __post_init__(self) -> None:
        if self.plan_version < 1:
            raise ValueError("plan_version must be >= 1")
        ids = [n.operation_id for n in self.nodes]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate operation_id")


def topological_order(nodes: tuple[OperationNode, ...]) -> tuple[str, ...]:
    """Deterministic topological order; raises on unknown dependency or cycle."""
    known = {n.operation_id for n in nodes}
    pending = {n.operation_id: set(n.depends_on) for n in nodes}
    if any(not deps <= known for deps in pending.values()):
        raise ValueError("dependency on unknown operation")
    order: list[str] = []
    while pending:
        ready = sorted(op for op, deps in pending.items() if not deps)
        if not ready:
            raise ValueError("operations_dag is not acyclic")
        for op in ready:
            order.append(op)
            del pending[op]
        for deps in pending.values():
            deps.difference_update(ready)
    return tuple(order)


def replan_is_valid(previous: ExecutionPlanView, replanned: ExecutionPlanView) -> bool:
    """Replanning creates a new version and a new hash; the old plan is never mutated."""
    return (
        replanned.plan_id == previous.plan_id
        and replanned.tenant_id == previous.tenant_id
        and replanned.plan_version > previous.plan_version
        and replanned.plan_hash != previous.plan_hash
    )
