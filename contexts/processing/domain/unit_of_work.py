"""FOUND-0017: transactional boundary ports for Processing, free of any ORM or driver."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from types import TracebackType
from typing import Literal, Protocol, Self
from uuid import UUID

AggregateType = Literal["WorkflowRun", "Operation", "Job", "TaskAttempt"]
AGGREGATE_TYPES = frozenset({"WorkflowRun", "Operation", "Job", "TaskAttempt"})
OutboxStatus = Literal["PENDING", "PUBLISHED", "FAILED"]
OUTBOX_STATUSES = frozenset({"PENDING", "PUBLISHED", "FAILED"})


def _require_aware(value: datetime, name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")


@dataclass(frozen=True)
class OutboxMessage:
    """Integration event written with state in the same commit; never mutated afterwards."""

    message_id: UUID
    tenant_id: UUID
    aggregate_type: AggregateType
    aggregate_id: UUID
    event_type: str
    schema_version: str
    payload: str
    occurred_at: datetime
    idempotency_key: str

    def __post_init__(self) -> None:
        if self.aggregate_type not in AGGREGATE_TYPES:
            raise ValueError("aggregate_type must be owned by Processing")
        for name in ("event_type", "schema_version", "idempotency_key"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be blank")
        _require_aware(self.occurred_at, "occurred_at")


@dataclass(frozen=True)
class OperationRecord:
    """Append-only registration of a state change performed inside a unit of work."""

    tenant_id: UUID
    aggregate_type: AggregateType
    aggregate_id: UUID
    operation: str
    recorded_at: datetime

    def __post_init__(self) -> None:
        if self.aggregate_type not in AGGREGATE_TYPES:
            raise ValueError("aggregate_type must be owned by Processing")
        if not self.operation.strip():
            raise ValueError("operation must not be blank")
        _require_aware(self.recorded_at, "recorded_at")


class TransactionalOutbox(Protocol):
    """Outbox bound to the current unit of work: enqueue shares its commit."""

    def enqueue(self, message: OutboxMessage) -> None: ...


class UnitOfWork(Protocol):
    """Transaction boundary; state and outbox messages become visible atomically."""

    outbox: TransactionalOutbox

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    def register(self, record: OperationRecord) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class OutboxPublisher(Protocol):
    """Port to the broker; publishing must tolerate redelivery of the same key."""

    def publish(self, message: OutboxMessage) -> None: ...


class OutboxStore(Protocol):
    """Read/mark side used by the dispatcher; only committed messages are visible."""

    def pending(self, limit: int) -> Sequence[OutboxMessage]: ...

    def mark_published(self, message_id: UUID, published_at: datetime) -> None: ...


class OutboxDispatcher:
    """Idempotent post-commit dispatcher; failures stay pending for reconciliation."""

    def __init__(self, store: OutboxStore, publisher: OutboxPublisher) -> None:
        self._store = store
        self._publisher = publisher

    def dispatch(self, limit: int = 100) -> int:
        if limit < 1:
            raise ValueError("limit must be positive")
        published = 0
        for message in self._store.pending(limit):
            self._publisher.publish(message)
            self._store.mark_published(message.message_id, datetime.now(UTC))
            published += 1
        return published


@dataclass(frozen=True)
class RetryPolicy:
    """FOUND-0018: exponential backoff, delay = min(base * exponent ** attempts, max)."""

    max_attempts: int = 5
    base_seconds: int = 1
    exponent: int = 2
    max_seconds: int = 300

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be positive")
        if self.base_seconds < 1 or self.exponent < 1:
            raise ValueError("base_seconds and exponent must be positive")
        if self.max_seconds < self.base_seconds:
            raise ValueError("max_seconds must be >= base_seconds")

    def delay_seconds(self, attempt_count: int) -> int:
        if attempt_count < 0:
            raise ValueError("attempt_count must not be negative")
        return min(self.base_seconds * int(self.exponent**attempt_count), self.max_seconds)


@dataclass(frozen=True)
class OutboxRecord:
    """FOUND-0018: persisted outbox row; the message is immutable, delivery state is replaced."""

    message: OutboxMessage
    status: OutboxStatus
    attempt_count: int
    max_attempts: int
    next_attempt_at: datetime
    correlation_id: str
    trace_id: str
    last_error: str | None = None
    published_at: datetime | None = None

    def __post_init__(self) -> None:
        if self.status not in OUTBOX_STATUSES:
            raise ValueError("status must be PENDING, PUBLISHED or FAILED")
        if self.max_attempts < 1 or not 0 <= self.attempt_count <= self.max_attempts:
            raise ValueError("attempt_count must be within 0..max_attempts")
        for name in ("correlation_id", "trace_id"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be blank")
        _require_aware(self.next_attempt_at, "next_attempt_at")
        if self.status == "PUBLISHED":
            if self.published_at is None:
                raise ValueError("PUBLISHED requires published_at")
            _require_aware(self.published_at, "published_at")
        elif self.published_at is not None:
            raise ValueError("published_at only allowed when PUBLISHED")
        if self.status == "FAILED" and (
            self.attempt_count < self.max_attempts or not (self.last_error or "").strip()
        ):
            raise ValueError("FAILED requires exhausted attempts and last_error")

    @property
    def dedup_scope(self) -> tuple[UUID, str, UUID, str]:
        m = self.message
        return (m.tenant_id, m.aggregate_type, m.aggregate_id, m.idempotency_key)

    def failed_attempt(self, error: str, now: datetime, policy: RetryPolicy) -> "OutboxRecord":
        """Register a publish failure: retry with backoff, or FAILED when exhausted."""
        if self.status != "PENDING":
            raise ValueError("only PENDING records can fail an attempt")
        attempts = self.attempt_count + 1
        status: OutboxStatus = "FAILED" if attempts >= self.max_attempts else "PENDING"
        return replace(
            self,
            status=status,
            attempt_count=attempts,
            last_error=error or "unknown error",
            next_attempt_at=now + timedelta(seconds=policy.delay_seconds(attempts)),
        )

    def published(self, now: datetime) -> "OutboxRecord":
        if self.status == "PUBLISHED":
            return self  # idempotent: redelivery keeps the first published_at
        if self.status != "PENDING":
            raise ValueError("only PENDING records can be published")
        return replace(self, status="PUBLISHED", published_at=now)


def assert_unique_dedup_scope(records: Sequence[OutboxRecord]) -> None:
    """idempotency_key is unique per (tenant, aggregate_type, aggregate_id)."""
    seen: set[tuple[UUID, str, UUID, str]] = set()
    for record in records:
        if record.dedup_scope in seen:
            raise ValueError("duplicate idempotency_key within tenant/aggregate scope")
        seen.add(record.dedup_scope)
