"""FOUND-0019: WorkflowRun and Operation aggregates (ADR-017/044/014), free of ORM or driver."""

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Literal
from uuid import UUID

WorkflowRunState = Literal[
    "PENDING",
    "RUNNING",
    "SUCCEEDED",
    "FAILED",
    "CANCEL_REQUESTED",
    "CANCELLED",
    "TIMED_OUT",
    "BLOCKED",
]
WORKFLOW_RUN_STATES = frozenset(
    {
        "PENDING",
        "RUNNING",
        "SUCCEEDED",
        "FAILED",
        "CANCEL_REQUESTED",
        "CANCELLED",
        "TIMED_OUT",
        "BLOCKED",
    }
)
WORKFLOW_RUN_TERMINAL_STATES = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "TIMED_OUT"})
OperationState = Literal[
    "PLANNED", "READY", "RUNNING", "SUCCEEDED", "FAILED", "CANCELLED", "SKIPPED"
]
OPERATION_STATES = frozenset(
    {"PLANNED", "READY", "RUNNING", "SUCCEEDED", "FAILED", "CANCELLED", "SKIPPED"}
)
OPERATION_TERMINAL_STATES = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "SKIPPED"})


def _require_aware(value: datetime, name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")


def _require_uuid7(value: UUID, name: str) -> None:
    if value.version != 7:
        raise ValueError(f"{name} must be a UUIDv7")


def _require_text(value: str, name: str) -> None:
    if not value.strip():
        raise ValueError(f"{name} must not be blank")


def _check_common(
    tenant_id: UUID,
    organization_id: UUID,
    project_id: UUID | None,
    created_at: datetime,
    updated_at: datetime,
    version: int,
) -> None:
    _require_uuid7(tenant_id, "tenant_id")
    _require_uuid7(organization_id, "organization_id")
    if project_id is not None:
        _require_uuid7(project_id, "project_id")
    _require_aware(created_at, "created_at")
    _require_aware(updated_at, "updated_at")
    if updated_at < created_at:
        raise ValueError("updated_at must not precede created_at")
    if version < 1:
        raise ValueError("version must be positive")


@dataclass(frozen=True)
class WorkflowRun:
    """Aggregate root of the execution intent; retries never create a new run."""

    workflow_run_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    state: WorkflowRunState
    idempotency_key: str
    correlation_id: str
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    version: int = 1

    def __post_init__(self) -> None:
        _require_uuid7(self.workflow_run_id, "workflow_run_id")
        _require_uuid7(self.created_by, "created_by")
        _check_common(
            self.tenant_id,
            self.organization_id,
            self.project_id,
            self.created_at,
            self.updated_at,
            self.version,
        )
        if self.state not in WORKFLOW_RUN_STATES:
            raise ValueError("invalid WorkflowRun state")
        _require_text(self.idempotency_key, "idempotency_key")
        _require_text(self.correlation_id, "correlation_id")

    def transition(self, state: WorkflowRunState, now: datetime) -> "WorkflowRun":
        """Server-side state change: bumps version and updated_at; terminal states are final."""
        if self.state in WORKFLOW_RUN_TERMINAL_STATES:
            raise ValueError("terminal WorkflowRun cannot change state")
        return replace(self, state=state, updated_at=now, version=self.version + 1)


@dataclass(frozen=True)
class Operation:
    """Logical step of a WorkflowRun with its own identity, state, version and timestamps."""

    operation_id: UUID
    workflow_run_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    operation_type: str
    sequence: int
    state: OperationState
    input_artifact_ids: tuple[str, ...]
    expected_output_types: tuple[str, ...]
    created_at: datetime
    updated_at: datetime
    version: int = 1

    def __post_init__(self) -> None:
        _require_uuid7(self.operation_id, "operation_id")
        _require_uuid7(self.workflow_run_id, "workflow_run_id")
        _check_common(
            self.tenant_id,
            self.organization_id,
            self.project_id,
            self.created_at,
            self.updated_at,
            self.version,
        )
        if self.state not in OPERATION_STATES:
            raise ValueError("invalid Operation state")
        _require_text(self.operation_type, "operation_type")
        if self.sequence < 0:
            raise ValueError("sequence must not be negative")
        for item in (*self.input_artifact_ids, *self.expected_output_types):
            _require_text(item, "artifact reference or output type")

    def transition(self, state: OperationState, now: datetime) -> "Operation":
        if self.state in OPERATION_TERMINAL_STATES:
            raise ValueError("terminal Operation cannot change state")
        return replace(self, state=state, updated_at=now, version=self.version + 1)


def assert_operations_belong_to(run: WorkflowRun, operations: tuple[Operation, ...]) -> None:
    """Operations share tenant/organization/project of the run and have unique sequences."""
    sequences: set[int] = set()
    for op in operations:
        if (op.workflow_run_id, op.tenant_id, op.organization_id, op.project_id) != (
            run.workflow_run_id,
            run.tenant_id,
            run.organization_id,
            run.project_id,
        ):
            raise ValueError("operation scope differs from its WorkflowRun")
        if op.sequence in sequences:
            raise ValueError("duplicate operation sequence within WorkflowRun")
        sequences.add(op.sequence)
