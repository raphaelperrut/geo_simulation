"""FOUND-0017: transactional boundary ports for Processing, free of any ORM or driver."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from types import TracebackType
from typing import Literal, Protocol, Self
from uuid import UUID

AggregateType = Literal["WorkflowRun", "Operation", "Job", "TaskAttempt"]
AGGREGATE_TYPES = frozenset({"WorkflowRun", "Operation", "Job", "TaskAttempt"})
OutboxStatus = Literal["PENDING", "PUBLISHED"]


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
