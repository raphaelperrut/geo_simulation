"""FOUND-0022: Job/TaskAttempt state machine, lease timeout and cooperative cancellation.

Reuses the FOUND-0020 entities and 9-state vocabulary (not redeclared) and only adds the
transition map, timeout derivation and cancel token. Pure domain: no ORM, driver or clock;
the caller passes ``now``. The official-output compare-and-set (FOUND-0021) is not touched:
cancellation and retry never write ``publication_version``.

Modelling rules (ADR-019): CANCELLING and PREPARING/EXECUTING/COMPOSITING/PUBLISHING are
``progress_phase``; LEASED is derived from ``worker_id``/``lease_expires_at``;
COMPLETED_AFTER_CANCEL_REQUEST is a ``completion_disposition``. None is ever a state.
Declared premise (no approved product trigger invented): QUEUED<->BLOCKED and
RUNNING->BLOCKED are allowed; what causes BLOCKED is out of scope.
"""

import threading
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Literal, Protocol

from contexts.processing.domain.job import (
    COMPLETION_DISPOSITIONS,
    JOB_STATES,
    JOB_TERMINAL_STATES,
    Job,
    JobState,
    TaskAttempt,
)
from contexts.processing.domain.workflow_run import _require_aware, _require_text

TRANSITIONS: dict[str, frozenset[str]] = {
    "PENDING": frozenset({"QUEUED", "CANCEL_REQUESTED", "FAILED"}),
    "QUEUED": frozenset({"RUNNING", "BLOCKED", "CANCEL_REQUESTED", "TIMED_OUT", "FAILED"}),
    "RUNNING": frozenset({"SUCCEEDED", "FAILED", "CANCEL_REQUESTED", "TIMED_OUT", "BLOCKED"}),
    "BLOCKED": frozenset({"QUEUED", "CANCEL_REQUESTED"}),
    "CANCEL_REQUESTED": frozenset({"CANCELLED", "SUCCEEDED", "FAILED", "TIMED_OUT"}),
    "SUCCEEDED": frozenset(),
    "FAILED": frozenset(),
    "CANCELLED": frozenset(),
    "TIMED_OUT": frozenset(),
}
assert set(TRANSITIONS) == JOB_STATES  # exhaustive: every canonical state has an entry

AFTER_CANCEL = "COMPLETED_AFTER_CANCEL_REQUEST"

CancelCheckpoint = Literal[
    "BEFORE_DOWNLOAD",
    "BEFORE_MODEL_LOAD",
    "BEFORE_INFERENCE",
    "BETWEEN_TILES",
    "BEFORE_COMPOSITION",
    "BEFORE_PUBLICATION",
]
CANCEL_CHECKPOINTS: tuple[str, ...] = (
    "BEFORE_DOWNLOAD",
    "BEFORE_MODEL_LOAD",
    "BEFORE_INFERENCE",
    "BETWEEN_TILES",
    "BEFORE_COMPOSITION",
    "BEFORE_PUBLICATION",
)


class InvalidTransitionError(ValueError):
    """Transition outside the map or violating a cancellation invariant (always audited)."""


@dataclass(frozen=True)
class TransitionAudit:
    subject: Literal["Job", "TaskAttempt"]
    subject_id: str
    tenant_id: str
    from_state: str
    to_state: str
    accepted: bool
    reason: str
    at: datetime
    completion_disposition: str | None = None


class AuditSink(Protocol):
    def record(self, entry: TransitionAudit) -> None: ...


def _decide(
    current: str,
    target: str,
    disposition: str | None,
    executor_confirmed: bool,
) -> str | None:
    """Returns the rejection reason, or None when the transition is allowed."""
    if target not in JOB_STATES or current not in JOB_STATES:
        return "unknown state"
    if current in JOB_TERMINAL_STATES:
        return "terminal state cannot be re-entered"
    if target not in TRANSITIONS[current]:
        return "transition not in map"
    if disposition is not None and disposition not in COMPLETION_DISPOSITIONS:
        return "invalid completion_disposition"
    if current == "CANCEL_REQUESTED" and target == "CANCELLED" and not executor_confirmed:
        return "CANCELLED requires executor confirmation"
    if current == "CANCEL_REQUESTED" and target == "SUCCEEDED" and disposition != AFTER_CANCEL:
        return "SUCCEEDED after cancel request requires COMPLETED_AFTER_CANCEL_REQUEST"
    if disposition == AFTER_CANCEL and (current, target) != ("CANCEL_REQUESTED", "SUCCEEDED"):
        return "COMPLETED_AFTER_CANCEL_REQUEST only applies to CANCEL_REQUESTED->SUCCEEDED"
    return None


def _audit(
    sink: AuditSink,
    subject: Literal["Job", "TaskAttempt"],
    subject_id: object,
    tenant_id: object,
    current: str,
    target: str,
    reason: str,
    now: datetime,
    disposition: str | None,
    accepted: bool,
) -> None:
    sink.record(
        TransitionAudit(
            subject,
            str(subject_id),
            str(tenant_id),
            current,
            target,
            accepted,
            reason,
            now,
            disposition,
        )
    )


def transition_job(
    job: Job,
    target: JobState,
    now: datetime,
    audit: AuditSink | None = None,
    *,
    reason: str,
    completion_disposition: str | None = None,
    executor_confirmed: bool = False,
) -> Job:
    """Validate a Job transition and report the decision when an audit sink is supplied."""
    _require_aware(now, "now")
    _require_text(reason, "reason")
    problem = _decide(job.state, target, completion_disposition, executor_confirmed)
    if audit is not None:
        _audit(
            audit,
            "Job",
            job.job_id,
            job.tenant_id,
            job.state,
            target,
            reason if problem is None else problem,
            now,
            completion_disposition,
            problem is None,
        )
    if problem is not None:
        raise InvalidTransitionError(problem)
    return job.transition(target, now)


def transition_attempt(
    attempt: TaskAttempt,
    target: JobState,
    now: datetime,
    audit: AuditSink,
    *,
    reason: str,
    completion_disposition: str | None = None,
    executor_confirmed: bool = False,
) -> TaskAttempt:
    """Same map for the physical attempt; records disposition and the CANCELLING phase."""
    _require_aware(now, "now")
    _require_text(reason, "reason")
    problem = _decide(attempt.state, target, completion_disposition, executor_confirmed)
    ok = problem is None
    _audit(
        audit,
        "TaskAttempt",
        attempt.task_attempt_id,
        attempt.tenant_id,
        attempt.state,
        target,
        reason if ok else problem or "",
        now,
        completion_disposition,
        ok,
    )
    if problem is not None:
        raise InvalidTransitionError(problem)
    moved = attempt.transition(target, now)
    if target == "CANCEL_REQUESTED":
        return replace(moved, progress_phase="CANCELLING")
    if target == "SUCCEEDED":
        return replace(moved, completion_disposition=completion_disposition or "NORMAL")
    return moved


# --- lease / timeout (single deadline source: lease_expires_at) ---------------------------


def is_leased(attempt: TaskAttempt, now: datetime) -> bool:
    """LEASED is a derived condition, never a state."""
    return (
        attempt.worker_id is not None
        and attempt.lease_expires_at is not None
        and now < attempt.lease_expires_at
    )


def lease_expired(attempt: TaskAttempt, now: datetime) -> bool:
    return attempt.lease_expires_at is not None and now >= attempt.lease_expires_at


def timeout_due(state: str, deadline: datetime | None, now: datetime, leased: bool) -> bool:
    """QUEUED without worker or RUNNING with an expired lease is due; heartbeat is not used.

    ``deadline`` is the clock-derived lease deadline (lease_expires_at, or the queue
    deadline recorded in the same field's policy for a QUEUED job without worker).
    """
    if deadline is None or now < deadline:
        return False
    if state == "QUEUED":
        return not leased
    return state == "RUNNING"


def apply_timeout(
    job: Job,
    attempt: TaskAttempt | None,
    deadline: datetime | None,
    now: datetime,
    audit: AuditSink,
) -> Job:
    """Moves a QUEUED/RUNNING Job to TIMED_OUT when its deadline passed; otherwise unchanged."""
    leased = attempt is not None and attempt.worker_id is not None
    if not timeout_due(job.state, deadline, now, leased):
        return job
    return transition_job(job, "TIMED_OUT", now, audit, reason="lease deadline expired")


# --- cooperative cancellation -------------------------------------------------------------


class CancelRequested(Exception):
    """Raised at a checkpoint once cancellation was requested; the executor then confirms."""

    def __init__(self, checkpoint: str) -> None:
        super().__init__(f"cancel requested; observed at {checkpoint}")
        self.checkpoint = checkpoint


class CancelToken:
    """Verifiable cooperative flag. It never interrupts a running (GPU) kernel by itself:
    it is only observed at the six normative checkpoints."""

    def __init__(self) -> None:
        self._event = threading.Event()
        self.observed: list[str] = []

    def request(self) -> None:
        self._event.set()

    @property
    def requested(self) -> bool:
        return self._event.is_set()

    def check(self, checkpoint: str) -> None:
        if checkpoint not in CANCEL_CHECKPOINTS:
            raise ValueError("unknown cancel checkpoint")
        self.observed.append(checkpoint)
        if self._event.is_set():
            raise CancelRequested(checkpoint)
