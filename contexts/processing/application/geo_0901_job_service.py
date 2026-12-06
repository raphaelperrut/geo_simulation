"""GEO-0901: job lifecycle use cases (create, status, cancel, retry, timeout) over ports.

PostgreSQL is the source of truth (ADR-002): a job is stored before it is queued, and the queue
(Celery/Redis lives only in adapters) is never read for state. Transitions reuse the FOUND-0022
state machine; states and transitions are not redeclared here. Cancellation is cooperative:
a running job moves to CANCEL_REQUESTED and the executor confirms CANCELLED at a checkpoint.
Retry starts a new attempt of the same job (never a new job): the terminal state belongs to the
finished attempt, so the new attempt re-enters QUEUED without using the transition map.
"""

import contextlib
import secrets
import time
from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from typing import Any, Literal, Protocol
from uuid import UUID

from contexts.processing.domain.idempotency import (
    DedupKey,
    DedupPolicy,
    DedupRecord,
    DedupScope,
    compute_input_hash,
    compute_operation_fingerprint,
    decide_dedup,
)
from contexts.processing.domain.job import PROGRESS_PHASES, Job, JobState
from contexts.processing.domain.job_state_machine import (
    AFTER_CANCEL,
    InvalidTransitionError,
    transition_job,
)

QUEUE_CPU = "cpu"
QUEUE_GPU = "gpu"
QUEUE_EXPORT = "export"
QUEUE_ANALYSIS = "analysis"
QUEUE_MAINTENANCE = "maintenance"
QUEUES = (QUEUE_CPU, QUEUE_GPU, QUEUE_EXPORT, QUEUE_ANALYSIS, QUEUE_MAINTENANCE)

DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_TIMEOUT_SECONDS = 300
DEFAULT_STALLED_AFTER_SECONDS = 60
DEFAULT_SWEEP_LIMIT = 100
RETRYABLE_STATES = frozenset({"FAILED", "TIMED_OUT"})
UNSTARTED_STATES = frozenset({"PENDING", "QUEUED", "BLOCKED"})
ExecutionPhase = Literal["PREPARING", "EXECUTING", "COMPOSITING", "PUBLISHING"]
LeaseOwner = tuple[str, int]  # worker ID and attempt number


class JobNotFoundError(LookupError):
    """Unknown job or job of another tenant (indistinguishable on purpose)."""


class JobVersionConflictError(RuntimeError):
    """Compare-and-set lost: the stored version differs from the expected one."""


class IdempotencyConflictError(ValueError):
    """The idempotency key was reused with a different operation or input."""


class RetryNotAllowedError(ValueError):
    """Retry outside FAILED/TIMED_OUT or beyond max_attempts."""


class QueueUnavailableError(RuntimeError):
    """The broker could not be reached; the persisted job state is unaffected."""


@dataclass(frozen=True)
class JobRecord:
    """Authoritative row: the domain Job plus execution metadata of the current attempt."""

    job: Job
    job_type: str
    queue: str
    max_attempts: int
    timeout_seconds: int
    attempts: int = 0
    progress_phase: str | None = None
    completion_disposition: str | None = None
    worker_id: str | None = None
    lease_expires_at: datetime | None = None
    error_code: str | None = None
    payload: dict[str, Any] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if self.queue not in QUEUES:
            raise ValueError("unknown queue")
        if not self.job_type.strip():
            raise ValueError("job_type must not be blank")
        if self.max_attempts < 1 or self.timeout_seconds < 1:
            raise ValueError("max_attempts and timeout_seconds must be positive")
        if not 0 <= self.attempts <= self.max_attempts:
            raise ValueError("attempts out of range")
        if (self.worker_id is None) != (self.lease_expires_at is None):
            raise ValueError("worker_id and lease_expires_at are set together")

    @property
    def job_id(self) -> UUID:
        return self.job.job_id

    @property
    def tenant_id(self) -> UUID:
        return self.job.tenant_id

    @property
    def state(self) -> JobState:
        return self.job.state

    @property
    def version(self) -> int:
        return self.job.version


class JobRepository(Protocol):
    def insert(self, record: JobRecord) -> None: ...

    def get(self, tenant_id: UUID, job_id: UUID) -> JobRecord | None: ...

    def find_by_idempotency_key(
        self, tenant_id: UUID, idempotency_key: str
    ) -> JobRecord | None: ...

    def save(self, record: JobRecord, expected_version: int) -> None:
        """Compare-and-set; raises JobVersionConflictError instead of overwriting."""
        ...

    def save_transition(
        self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
    ) -> None:
        """Persist the state change and its history in one compare-and-set transaction."""
        ...

    def list_lease_expired(self, now: datetime) -> list[JobRecord]: ...

    def list_stalled(
        self, states: tuple[str, ...], older_than: datetime, limit: int
    ) -> list[JobRecord]:
        """Maintenance scan: rows in ``states`` with updated_at <= older_than, oldest first."""
        ...


class JobQueue(Protocol):
    """Transport port; implementations may raise QueueUnavailableError."""

    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None: ...

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None: ...


@dataclass(frozen=True)
class SweepSummary:
    """Outcome of one maintenance sweep."""

    recovered: int = 0
    republished: int = 0
    expired: int = 0


def new_uuid7(now_ms: int | None = None) -> UUID:
    """Time-ordered UUIDv7 (RFC 9562) without clock side effects in the domain."""
    millis = int(time.time() * 1000) if now_ms is None else now_ms
    raw = bytearray(millis.to_bytes(6, "big") + secrets.token_bytes(10))
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def _utcnow() -> datetime:
    return datetime.now(UTC)


class JobService:
    def __init__(
        self,
        repository: JobRepository,
        queue: JobQueue,
        dedup_policy: DedupPolicy | None = None,
    ) -> None:
        self._repository = repository
        self._queue = queue
        self._dedup_policy = dedup_policy or DedupPolicy()

    # --- helpers ---------------------------------------------------------------------------

    def _load(self, tenant_id: UUID, job_id: UUID) -> JobRecord:
        record = self._repository.get(tenant_id, job_id)
        if record is None:
            raise JobNotFoundError("job not found")
        return record

    def _move(
        self,
        record: JobRecord,
        target: JobState,
        now: datetime,
        reason: str,
        *,
        disposition: str | None = None,
        executor_confirmed: bool = False,
        **changes: object,
    ) -> JobRecord:
        job = transition_job(
            record.job,
            target,
            now,
            reason=reason,
            completion_disposition=disposition,
            executor_confirmed=executor_confirmed,
        )
        moved = replace(record, job=job, **changes)  # type: ignore[arg-type]
        self._repository.save_transition(moved, record.version, record.state, reason)
        return moved

    # --- use cases -------------------------------------------------------------------------

    def create_job(
        self,
        *,
        tenant_id: UUID,
        organization_id: UUID,
        project_id: UUID | None,
        job_type: str,
        queue: str,
        payload: object,
        idempotency_key: str,
        now: datetime | None = None,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    ) -> JobRecord:
        """PENDING is stored first; QUEUED is stored before the broker is asked to enqueue."""
        moment = now or _utcnow()
        scope = DedupScope(tenant_id, organization_id, project_id)
        key = DedupKey.of(scope, idempotency_key)
        if not isinstance(payload, dict):
            raise ValueError("job payload must be an object")
        try:
            stored_payload = deepcopy(payload)
            input_hash = compute_input_hash(stored_payload)
        except (TypeError, ValueError, RecursionError):
            raise ValueError("invalid job payload") from None
        fingerprint = compute_operation_fingerprint(job_type, input_hash)
        existing = self._repository.find_by_idempotency_key(tenant_id, key.idempotency_key)
        previous = None
        if existing is not None:
            previous = DedupRecord.create(
                key,
                existing.job.operation_fingerprint,
                existing.job.input_hash,
                existing.job_id,
                existing.job.created_at,
                self._dedup_policy,
            )
        decision = decide_dedup(previous, key, fingerprint, input_hash, moment)
        if decision.outcome == "CONFLICT":
            raise IdempotencyConflictError("idempotency key reused with different input")
        if decision.outcome == "REPLAY" and existing is not None:
            return existing
        job = Job(
            job_id=new_uuid7(),
            operation_id=new_uuid7(),
            tenant_id=tenant_id,
            organization_id=organization_id,
            project_id=project_id,
            state="PENDING",
            idempotency_key=key.idempotency_key,
            operation_fingerprint=fingerprint,
            input_hash=input_hash,
            created_at=moment,
            updated_at=moment,
            queue=queue,
        )
        record = JobRecord(
            job=job,
            job_type=job_type,
            queue=queue,
            max_attempts=max_attempts,
            timeout_seconds=timeout_seconds,
            payload=stored_payload,
        )
        self._repository.insert(record)
        queued = self._move(record, "QUEUED", moment, "persisted; handed to the queue")
        self._publish(queued)
        return queued

    def _publish(self, record: JobRecord) -> None:
        try:
            self._queue.enqueue(record.tenant_id, record.job_id, record.queue)
        except QueueUnavailableError:
            return  # state stays QUEUED in PostgreSQL; the broker never owns it

    def republish(self, tenant_id: UUID, job_id: UUID) -> JobRecord:
        """Re-sends a QUEUED job after a broker outage (idempotent for the worker)."""
        record = self._load(tenant_id, job_id)
        if record.state == "QUEUED":
            self._queue.enqueue(record.tenant_id, record.job_id, record.queue)
        return record

    def get_status(self, tenant_id: UUID, job_id: UUID) -> JobRecord:
        return self._load(tenant_id, job_id)

    def request_cancel(
        self, tenant_id: UUID, job_id: UUID, now: datetime | None = None
    ) -> JobRecord:
        moment = now or _utcnow()
        record = self._load(tenant_id, job_id)
        if record.state in ("CANCEL_REQUESTED", "CANCELLED"):
            return record
        was_unstarted = record.state in UNSTARTED_STATES
        requested = self._move(
            record,
            "CANCEL_REQUESTED",
            moment,
            "cancellation requested",
            progress_phase="CANCELLING",
        )
        # On broker failure the worker re-reads the state before starting and at checkpoints.
        with contextlib.suppress(QueueUnavailableError):
            self._queue.cancel(tenant_id, job_id)
        if was_unstarted:  # no executor holds it: the service itself confirms
            return self._move(
                requested,
                "CANCELLED",
                moment,
                "cancelled before execution",
                executor_confirmed=True,
            )
        return requested

    def retry(self, tenant_id: UUID, job_id: UUID, now: datetime | None = None) -> JobRecord:
        moment = now or _utcnow()
        record = self._load(tenant_id, job_id)
        if record.state not in RETRYABLE_STATES:
            raise RetryNotAllowedError("retry only from FAILED or TIMED_OUT")
        if record.attempts >= record.max_attempts:
            raise RetryNotAllowedError("max_attempts reached")
        fresh = replace(
            record,
            job=replace(record.job, state="QUEUED", updated_at=moment, version=record.version + 1),
            progress_phase=None,
            completion_disposition=None,
            worker_id=None,
            lease_expires_at=None,
            error_code=None,
        )
        self._repository.save_transition(fresh, record.version, record.state, "retry")
        self._publish(fresh)
        return fresh

    def expire_leases(self, now: datetime | None = None) -> list[JobRecord]:
        """Maintenance sweep: RUNNING/CANCEL_REQUESTED with an expired lease -> TIMED_OUT."""
        moment = now or _utcnow()
        expired: list[JobRecord] = []
        for record in self._repository.list_lease_expired(moment):
            try:
                expired.append(
                    self._move(
                        record,
                        "TIMED_OUT",
                        moment,
                        "lease deadline expired",
                        worker_id=None,
                        lease_expires_at=None,
                        error_code="LEASE_EXPIRED",
                    )
                )
            except JobVersionConflictError:
                continue  # the worker finished or renewed concurrently
        return expired

    def recover_stalled(
        self,
        now: datetime | None = None,
        *,
        stalled_after_seconds: int = DEFAULT_STALLED_AFTER_SECONDS,
        limit: int = DEFAULT_SWEEP_LIMIT,
    ) -> SweepSummary:
        """Maintenance sweep: PENDING -> QUEUED (CAS) and republish; republish stalled QUEUED.

        Republishing QUEUED is safe because the worker only starts QUEUED jobs (CAS on start).
        A lost compare-and-set means someone else moved the job: it is skipped, not an error.
        """
        moment = now or _utcnow()
        threshold = moment - timedelta(seconds=stalled_after_seconds)
        recovered = republished = 0
        for record in self._repository.list_stalled(("PENDING", "QUEUED"), threshold, limit):
            if record.state == "PENDING":
                try:
                    queued = self._move(record, "QUEUED", moment, "stalled PENDING recovered")
                except JobVersionConflictError:
                    continue
                self._publish(queued)
                recovered += 1
            elif record.state == "QUEUED":
                try:
                    self._queue.enqueue(record.tenant_id, record.job_id, record.queue)
                except QueueUnavailableError:
                    continue
                republished += 1
        expired = len(self.expire_leases(moment))
        return SweepSummary(recovered, republished, expired)

    # --- executor side (used by the worker) ---------------------------------------------------

    def start(
        self, tenant_id: UUID, job_id: UUID, worker_id: str, now: datetime | None = None
    ) -> JobRecord | None:
        """QUEUED -> RUNNING with a lease; None when the job must not run (cancelled, taken)."""
        moment = now or _utcnow()
        record = self._load(tenant_id, job_id)
        if record.state != "QUEUED":
            return None
        try:
            return self._move(
                record,
                "RUNNING",
                moment,
                "worker lease acquired",
                attempts=record.attempts + 1,
                progress_phase="PREPARING",
                worker_id=worker_id,
                lease_expires_at=moment + timedelta(seconds=record.timeout_seconds),
            )
        except JobVersionConflictError:
            return None

    def cancel_requested(self, tenant_id: UUID, job_id: UUID) -> bool:
        return self._load(tenant_id, job_id).state == "CANCEL_REQUESTED"

    @staticmethod
    def _check_lease(record: JobRecord, worker_id: str, now: datetime, attempt: int | None) -> None:
        if (
            record.worker_id != worker_id
            or (attempt is not None and record.attempts != attempt)
            or record.lease_expires_at is None
            or record.lease_expires_at <= now
        ):
            raise JobVersionConflictError("job lease lost")

    def renew_lease(
        self,
        tenant_id: UUID,
        job_id: UUID,
        worker_id: str,
        now: datetime,
        *,
        attempt: int | None = None,
    ) -> Literal["RENEWED", "LOST"]:
        """Refresh an active lease using the same version CAS as the timeout sweep."""
        try:
            record = self._load(tenant_id, job_id)
            if record.state != "RUNNING":
                return "LOST"
            self._check_lease(record, worker_id, now, attempt)
            # Bump the version so a sweep that read the previous deadline cannot win.
            renewed = replace(
                record,
                job=replace(record.job, version=record.version + 1),
                lease_expires_at=now + timedelta(seconds=record.timeout_seconds),
            )
            self._repository.save(renewed, record.version)
        except (JobNotFoundError, JobVersionConflictError):
            return "LOST"
        return "RENEWED"

    def set_phase(
        self,
        tenant_id: UUID,
        job_id: UUID,
        phase: ExecutionPhase,
        now: datetime,
        *,
        lease_owner: LeaseOwner,
    ) -> None:
        if phase not in PROGRESS_PHASES - {"CANCELLING"}:
            raise ValueError("invalid execution phase")
        record = self._executor_record(tenant_id, job_id, now, lease_owner)
        if record.state != "RUNNING":
            raise InvalidTransitionError("execution phase requires a running job")
        if record.progress_phase == phase:
            return
        updated = replace(
            record,
            job=replace(record.job, version=record.version + 1, updated_at=now),
            progress_phase=phase,
        )
        self._repository.save_transition(
            updated, record.version, record.state, "worker phase changed"
        )

    def _executor_record(
        self, tenant_id: UUID, job_id: UUID, now: datetime, lease_owner: LeaseOwner | None
    ) -> JobRecord:
        record = self._load(tenant_id, job_id)
        if lease_owner is not None:
            worker_id, attempt = lease_owner
            self._check_lease(record, worker_id, now, attempt)
        return record

    def finish_success(
        self,
        tenant_id: UUID,
        job_id: UUID,
        now: datetime | None = None,
        *,
        lease_owner: LeaseOwner | None = None,
    ) -> JobRecord:
        moment = now or _utcnow()
        record = self._executor_record(tenant_id, job_id, moment, lease_owner)
        after_cancel = record.state == "CANCEL_REQUESTED"
        return self._move(
            record,
            "SUCCEEDED",
            moment,
            "worker finished",
            disposition=AFTER_CANCEL if after_cancel else None,
            completion_disposition=AFTER_CANCEL if after_cancel else "NORMAL",
            progress_phase=None,
            worker_id=None,
            lease_expires_at=None,
        )

    def finish_failure(
        self,
        tenant_id: UUID,
        job_id: UUID,
        error_code: str,
        now: datetime | None = None,
        *,
        lease_owner: LeaseOwner | None = None,
    ) -> JobRecord:
        moment = now or _utcnow()
        record = self._executor_record(tenant_id, job_id, moment, lease_owner)
        return self._move(
            record,
            "FAILED",
            moment,
            "worker failed",
            error_code=error_code,
            worker_id=None,
            lease_expires_at=None,
        )

    def confirm_cancelled(
        self,
        tenant_id: UUID,
        job_id: UUID,
        now: datetime | None = None,
        *,
        lease_owner: LeaseOwner | None = None,
    ) -> JobRecord:
        moment = now or _utcnow()
        record = self._executor_record(tenant_id, job_id, moment, lease_owner)
        return self._move(
            record,
            "CANCELLED",
            moment,
            "executor confirmed cancellation",
            executor_confirmed=True,
            worker_id=None,
            lease_expires_at=None,
        )
