"""FOUND-0020: Job (logical unit) and TaskAttempt (physical attempt), free of ORM or driver."""

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Literal
from uuid import UUID

from contexts.processing.domain.workflow_run import (
    _check_common,
    _require_aware,
    _require_text,
    _require_uuid7,
)

JobState = Literal[
    "PENDING",
    "QUEUED",
    "RUNNING",
    "SUCCEEDED",
    "FAILED",
    "CANCEL_REQUESTED",
    "CANCELLED",
    "TIMED_OUT",
    "BLOCKED",
]
JOB_STATES = frozenset(
    {
        "PENDING",
        "QUEUED",
        "RUNNING",
        "SUCCEEDED",
        "FAILED",
        "CANCEL_REQUESTED",
        "CANCELLED",
        "TIMED_OUT",
        "BLOCKED",
    }
)
JOB_TERMINAL_STATES = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "TIMED_OUT"})
# Same normative vocabulary as the shared workflow-execution schema (attempts[].state).
TaskAttemptState = JobState
TASK_ATTEMPT_STATES = JOB_STATES
TASK_ATTEMPT_TERMINAL_STATES = JOB_TERMINAL_STATES
PROGRESS_PHASES = frozenset({"PREPARING", "EXECUTING", "COMPOSITING", "PUBLISHING", "CANCELLING"})
COMPLETION_DISPOSITIONS = frozenset({"NORMAL", "COMPLETED_AFTER_CANCEL_REQUEST"})

LifecycleLabel = Literal[
    "pending",
    "preparing",
    "running",
    "compositing",
    "publishing",
    "completed",
    "failed",
    "cancelled",
]
_LIFECYCLE_BY_STATE: dict[JobState, LifecycleLabel] = {
    "PENDING": "pending",
    "QUEUED": "pending",
    "BLOCKED": "pending",
    "RUNNING": "running",
    "CANCEL_REQUESTED": "running",
    "SUCCEEDED": "completed",
    "FAILED": "failed",
    "TIMED_OUT": "failed",
    "CANCELLED": "cancelled",
}
_LIFECYCLE_BY_RUNNING_PHASE: dict[str, LifecycleLabel] = {
    "PREPARING": "preparing",
    "EXECUTING": "running",
    "COMPOSITING": "compositing",
    "PUBLISHING": "publishing",
}


def lifecycle_label(state: JobState, progress_phase: str | None) -> LifecycleLabel:
    """Project the canonical state and phase onto the public EditJob lifecycle.

    QUEUED and BLOCKED are pending while they wait. CANCEL_REQUESTED remains running
    until resolved, with CANCELLING exposed separately as a phase. TIMED_OUT is failed.
    Only RUNNING uses execution phases to refine its label.
    """
    if state == "RUNNING" and progress_phase is not None:
        return _LIFECYCLE_BY_RUNNING_PHASE.get(progress_phase, "running")
    return _LIFECYCLE_BY_STATE[state]


@dataclass(frozen=True)
class TaskAttempt:
    """Physical attempt of a Job; progress/error metadata, never the authoritative Job state."""

    task_attempt_id: UUID
    job_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    attempt_number: int
    state: TaskAttemptState
    created_at: datetime
    updated_at: datetime
    worker_id: str | None = None
    lease_expires_at: datetime | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    error_code: str | None = None
    output_artifact_ids: tuple[str, ...] = ()
    progress_phase: str | None = None
    completion_disposition: str | None = None
    version: int = 1

    def __post_init__(self) -> None:
        _require_uuid7(self.task_attempt_id, "task_attempt_id")
        _require_uuid7(self.job_id, "job_id")
        _check_common(
            self.tenant_id,
            self.organization_id,
            self.project_id,
            self.created_at,
            self.updated_at,
            self.version,
        )
        if self.attempt_number < 1:
            raise ValueError("attempt_number must be positive")
        if self.state not in TASK_ATTEMPT_STATES:
            raise ValueError("invalid TaskAttempt state")
        for value, name in (
            (self.lease_expires_at, "lease_expires_at"),
            (self.started_at, "started_at"),
            (self.finished_at, "finished_at"),
        ):
            if value is not None:
                _require_aware(value, name)
        if (self.worker_id is None) != (self.lease_expires_at is None):
            raise ValueError("worker_id and lease_expires_at are set together")
        if self.worker_id is not None:
            _require_text(self.worker_id, "worker_id")
        if self.error_code is not None:
            _require_text(self.error_code, "error_code")
        if self.started_at is not None and self.started_at < self.created_at:
            raise ValueError("started_at must not precede created_at")
        if self.finished_at is not None and self.finished_at < (self.started_at or self.created_at):
            raise ValueError("finished_at must not precede start")
        for item in self.output_artifact_ids:
            _require_text(item, "output_artifact_id")
        if self.progress_phase is not None and self.progress_phase not in PROGRESS_PHASES:
            raise ValueError("invalid progress_phase")
        if (
            self.completion_disposition is not None
            and self.completion_disposition not in COMPLETION_DISPOSITIONS
        ):
            raise ValueError("invalid completion_disposition")

    def transition(self, state: TaskAttemptState, now: datetime) -> "TaskAttempt":
        """Bumps version and updated_at; terminal attempts are final."""
        if self.state in TASK_ATTEMPT_TERMINAL_STATES:
            raise ValueError("terminal TaskAttempt cannot change state")
        return replace(self, state=state, updated_at=now, version=self.version + 1)


@dataclass(frozen=True)
class Job:
    """Logical unit of an Operation and owner of the authoritative state; attempts are history."""

    job_id: UUID
    operation_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    state: JobState
    idempotency_key: str
    operation_fingerprint: str
    input_hash: str
    created_at: datetime
    updated_at: datetime
    queue: str | None = None
    priority: int | None = None
    attempts: tuple[TaskAttempt, ...] = ()
    official_output_artifact_id: str | None = None
    version: int = 1

    def __post_init__(self) -> None:
        _require_uuid7(self.job_id, "job_id")
        _require_uuid7(self.operation_id, "operation_id")
        _check_common(
            self.tenant_id,
            self.organization_id,
            self.project_id,
            self.created_at,
            self.updated_at,
            self.version,
        )
        if self.state not in JOB_STATES:
            raise ValueError("invalid Job state")
        _require_text(self.idempotency_key, "idempotency_key")
        _require_text(self.operation_fingerprint, "operation_fingerprint")
        if len(self.input_hash) != 64 or any(c not in "0123456789abcdef" for c in self.input_hash):
            raise ValueError("input_hash must be a lowercase sha256 hex digest")
        if self.queue is not None:
            _require_text(self.queue, "queue")
        if self.official_output_artifact_id is not None:
            _require_text(self.official_output_artifact_id, "official_output_artifact_id")
        numbers = [a.attempt_number for a in self.attempts]
        if numbers != list(range(1, len(numbers) + 1)):
            raise ValueError("attempt_number must be monotonic and unique per Job")
        for attempt in self.attempts:
            if (
                attempt.job_id,
                attempt.tenant_id,
                attempt.organization_id,
                attempt.project_id,
            ) != (self.job_id, self.tenant_id, self.organization_id, self.project_id):
                raise ValueError("TaskAttempt scope differs from its Job")

    def transition(self, state: JobState, now: datetime) -> "Job":
        """Server-side state change: bumps version and updated_at; terminal states are final."""
        if self.state in JOB_TERMINAL_STATES:
            raise ValueError("terminal Job cannot change state")
        return replace(self, state=state, updated_at=now, version=self.version + 1)

    def record_attempt(self, attempt: TaskAttempt, now: datetime) -> "Job":
        """Append-only history: a retry adds a new TaskAttempt, never a new Job."""
        if self.state in JOB_TERMINAL_STATES:
            raise ValueError("terminal Job cannot receive attempts")
        return replace(
            self, attempts=(*self.attempts, attempt), updated_at=now, version=self.version + 1
        )
