"""FOUND-0027: persistence/outbox contract tests (atomicity, tenant isolation, replay).

No real database (Banco=TEST_ONLY): in-memory fakes honour the FOUND-0017/0018 ports.
"""

import json
from collections.abc import Sequence
from dataclasses import FrozenInstanceError, asdict, fields
from datetime import UTC, datetime
from pathlib import Path
from types import TracebackType
from typing import Self
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.unit_of_work import (
    OperationRecord,
    OutboxDispatcher,
    OutboxMessage,
    OutboxRecord,
    OutboxStore,
    RetryPolicy,
    TransactionalOutbox,
    UnitOfWork,
)

pytestmark = pytest.mark.integration_database

ROOT = Path(__file__).resolve().parents[3]
PUBLIC = ROOT / "contexts/processing/contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)
TENANT_A = UUID(int=0xA)
TENANT_B = UUID(int=0xB)


def message(n: int = 1, tenant: UUID = TENANT_A, key: str | None = None) -> OutboxMessage:
    return OutboxMessage(
        message_id=UUID(int=100 + n),
        tenant_id=tenant,
        aggregate_type="Job",
        aggregate_id=UUID(int=200 + n),
        event_type="processing.job.queued",
        schema_version="1.0.0",
        payload="{}",
        occurred_at=NOW,
        idempotency_key=key or f"job-{n}-queued",
    )


def operation(n: int = 1, tenant: UUID = TENANT_A) -> OperationRecord:
    return OperationRecord(
        tenant_id=tenant,
        aggregate_type="Job",
        aggregate_id=UUID(int=200 + n),
        operation="queue",
        recorded_at=NOW,
    )


class FakeStore:
    """Tenant-scoped committed state + outbox; implements OutboxStore."""

    def __init__(self, tenant_id: UUID) -> None:
        self.tenant_id = tenant_id
        self.operations: list[OperationRecord] = []
        self.messages: list[OutboxMessage] = []
        self.published_at: dict[UUID, datetime] = {}

    def _check(self, tenant_id: UUID) -> None:
        if tenant_id != self.tenant_id:
            raise PermissionError("cross-tenant access rejected")

    def apply(self, ops: Sequence[OperationRecord], msgs: Sequence[OutboxMessage]) -> None:
        for item in (*ops, *msgs):
            self._check(item.tenant_id)  # type: ignore[attr-defined]
        self.operations.extend(ops)
        known = {m.idempotency_key for m in self.messages}
        for msg in msgs:  # dedup by idempotency_key within the aggregate scope
            if msg.idempotency_key not in known:
                self.messages.append(msg)
                known.add(msg.idempotency_key)

    def pending(self, limit: int) -> Sequence[OutboxMessage]:
        rows = [m for m in self.messages if m.message_id not in self.published_at]
        return [m for m in rows if m.tenant_id == self.tenant_id][:limit]

    def mark_published(self, message_id: UUID, published_at: datetime) -> None:
        self.published_at.setdefault(message_id, published_at)  # idempotent


class FakeOutbox:
    def __init__(self, uow: "FakeUnitOfWork") -> None:
        self._uow = uow

    def enqueue(self, msg: OutboxMessage) -> None:
        self._uow.store._check(msg.tenant_id)
        self._uow.staged_messages.append(msg)


class FakeUnitOfWork:
    def __init__(self, store: FakeStore) -> None:
        self.store = store
        self.outbox: TransactionalOutbox = FakeOutbox(self)
        self.staged_ops: list[OperationRecord] = []
        self.staged_messages: list[OutboxMessage] = []
        self.commits = 0
        self.rollbacks = 0

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self.staged_ops or self.staged_messages:
            self.rollback()  # never commit implicitly

    def register(self, record: OperationRecord) -> None:
        self.store._check(record.tenant_id)
        self.staged_ops.append(record)

    def commit(self) -> None:
        self.store.apply(self.staged_ops, self.staged_messages)
        self.staged_ops, self.staged_messages = [], []
        self.commits += 1

    def rollback(self) -> None:
        self.staged_ops, self.staged_messages = [], []
        self.rollbacks += 1


class FakePublisher:
    def __init__(self, fail_times: int = 0) -> None:
        self.fail_times = fail_times
        self.calls = 0
        self.delivered: dict[str, int] = {}  # idempotency_key -> effective publications
        self.seen: set[str] = set()

    def publish(self, msg: OutboxMessage) -> None:
        self.calls += 1
        if self.fail_times > 0:
            self.fail_times -= 1
            raise ConnectionError("broker unavailable")
        if msg.idempotency_key in self.seen:  # broker-side dedup on redelivery
            return
        self.seen.add(msg.idempotency_key)
        self.delivered[msg.idempotency_key] = self.delivered.get(msg.idempotency_key, 0) + 1


def _uow(store: FakeStore) -> UnitOfWork:
    return FakeUnitOfWork(store)


def _store(store: FakeStore) -> OutboxStore:
    return store


# ---------------------------------------------------------------- atomicity


def test_commit_publishes_state_and_outbox_together() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    uow = FakeUnitOfWork(store)
    with uow:
        uow.register(operation())
        uow.outbox.enqueue(message())
        assert store.operations == [] and store.pending(10) == []  # invisible pre-commit
        uow.commit()
    assert (uow.commits, uow.rollbacks) == (1, 0)
    assert store.operations == [operation()]
    assert [m.idempotency_key for m in store.pending(10)] == ["job-1-queued"]
    assert OutboxDispatcher(_store(store), publisher).dispatch() == 1
    assert publisher.delivered == {"job-1-queued": 1}


def test_rollback_publishes_nothing() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    uow = FakeUnitOfWork(store)
    with uow:
        uow.register(operation())
        uow.outbox.enqueue(message())
        uow.rollback()
    assert (uow.commits, uow.rollbacks) == (0, 1)
    assert store.operations == [] and store.pending(10) == []
    assert OutboxDispatcher(store, publisher).dispatch() == 0
    assert publisher.calls == 0


def test_exception_inside_block_rolls_back_without_commit() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    uow = FakeUnitOfWork(store)
    with pytest.raises(RuntimeError), uow:
        uow.register(operation())
        uow.outbox.enqueue(message())
        raise RuntimeError("domain failure")
    assert (uow.commits, uow.rollbacks) == (0, 1)
    assert store.operations == [] and store.messages == []
    assert OutboxDispatcher(store, publisher).dispatch() == 0 and publisher.calls == 0


def test_publisher_not_called_by_enqueue_or_commit() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    with FakeUnitOfWork(store) as uow:
        uow.outbox.enqueue(message())
        uow.commit()
    assert publisher.calls == 0  # publication is post-commit, via dispatcher only


# ---------------------------------------------------------- tenant isolation


def test_enqueue_cross_tenant_rejected_and_nothing_leaks() -> None:
    store_a = FakeStore(TENANT_A)
    uow = FakeUnitOfWork(store_a)
    with pytest.raises(PermissionError):
        uow.outbox.enqueue(message(tenant=TENANT_B))
    with pytest.raises(PermissionError):
        uow.register(operation(tenant=TENANT_B))
    uow.commit()
    assert store_a.messages == [] and store_a.operations == []


def test_pending_only_returns_own_tenant_messages() -> None:
    store_a, store_b = FakeStore(TENANT_A), FakeStore(TENANT_B)
    for store, tenant, n in ((store_a, TENANT_A, 1), (store_b, TENANT_B, 2)):
        with FakeUnitOfWork(store) as uow:
            uow.outbox.enqueue(message(n, tenant))
            uow.commit()
    assert {m.tenant_id for m in store_a.pending(10)} == {TENANT_A}
    assert {m.tenant_id for m in store_b.pending(10)} == {TENANT_B}
    assert all(m.tenant_id != TENANT_B for m in store_a.pending(10))


def test_commit_rejects_foreign_tenant_message_staged_directly() -> None:
    store_a = FakeStore(TENANT_A)
    with pytest.raises(PermissionError):
        store_a.apply([], [message(tenant=TENANT_B)])
    assert store_a.pending(10) == []


def test_dispatcher_on_tenant_store_never_publishes_other_tenant() -> None:
    store_a, publisher = FakeStore(TENANT_A), FakePublisher()
    with pytest.raises(PermissionError):
        store_a.apply([], [message(7, TENANT_B)])
    assert OutboxDispatcher(store_a, publisher).dispatch() == 0
    assert publisher.delivered == {}


# -------------------------------------------------------------------- replay


def test_replay_after_publisher_failure_publishes_exactly_once() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher(fail_times=1)
    with FakeUnitOfWork(store) as uow:
        uow.outbox.enqueue(message())
        uow.commit()
    dispatcher = OutboxDispatcher(store, publisher)
    with pytest.raises(ConnectionError):
        dispatcher.dispatch()
    assert len(store.pending(10)) == 1  # stays pending after failure
    assert dispatcher.dispatch() == 1
    assert dispatcher.dispatch() == 0
    assert publisher.delivered == {"job-1-queued": 1}
    assert publisher.calls == 2


def test_redelivery_after_crash_before_mark_published_is_deduplicated() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    with FakeUnitOfWork(store) as uow:
        uow.outbox.enqueue(message())
        uow.commit()
    publisher.publish(store.pending(1)[0])  # published, crash before mark_published
    assert OutboxDispatcher(store, publisher).dispatch() == 1  # replayed
    assert publisher.calls == 2 and publisher.delivered == {"job-1-queued": 1}


def test_duplicate_idempotency_key_is_enqueued_and_published_once() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    for n in (1, 2):  # distinct message_id, same idempotency_key
        with FakeUnitOfWork(store) as uow:
            uow.outbox.enqueue(message(n, key="same-key"))
            uow.commit()
    assert len(store.pending(10)) == 1
    OutboxDispatcher(store, publisher).dispatch()
    assert publisher.delivered == {"same-key": 1}


def test_mark_published_is_idempotent_and_keeps_first_timestamp() -> None:
    store = FakeStore(TENANT_A)
    msg = message()
    store.apply([], [msg])
    first, later = NOW, datetime(2026, 11, 17, tzinfo=UTC)
    store.mark_published(msg.message_id, first)
    store.mark_published(msg.message_id, later)
    assert store.published_at == {msg.message_id: first}
    assert store.pending(10) == []


def test_dispatch_respects_limit_and_validates_it() -> None:
    store, publisher = FakeStore(TENANT_A), FakePublisher()
    with FakeUnitOfWork(store) as uow:
        for n in (1, 2, 3):
            uow.outbox.enqueue(message(n))
        uow.commit()
    dispatcher = OutboxDispatcher(store, publisher)
    assert dispatcher.dispatch(limit=2) == 2
    assert dispatcher.dispatch(limit=2) == 1
    with pytest.raises(ValueError):
        dispatcher.dispatch(limit=0)


def test_outbox_record_replay_state_machine_is_idempotent() -> None:
    policy = RetryPolicy(max_attempts=2)
    record = OutboxRecord(
        message=message(),
        status="PENDING",
        attempt_count=0,
        max_attempts=2,
        next_attempt_at=NOW,
        correlation_id="corr-1",
        trace_id="trace-1",
    )
    retried = record.failed_attempt("boom", NOW, policy)
    assert (retried.status, retried.attempt_count) == ("PENDING", 1)
    done = retried.published(NOW)
    assert done.published(datetime(2027, 1, 1, tzinfo=UTC)) is done
    with pytest.raises(ValueError):
        done.failed_attempt("late", NOW, policy)


# -------------------------------------------------------------- JSON Schemas


def _validator(name: str) -> Draft202012Validator:
    schema = json.loads((PUBLIC / name).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _message_payload(msg: OutboxMessage) -> dict[str, object]:
    data = asdict(msg)
    for key in ("message_id", "tenant_id", "aggregate_id"):
        data[key] = str(data[key])
    data["occurred_at"] = msg.occurred_at.isoformat()
    return data


def _record_payload(record: OutboxRecord, policy: RetryPolicy) -> dict[str, object]:
    data = _message_payload(record.message)
    data.update(
        status=record.status,
        attempt_count=record.attempt_count,
        max_attempts=record.max_attempts,
        next_attempt_at=record.next_attempt_at.isoformat(),
        last_error=record.last_error,
        published_at=record.published_at.isoformat() if record.published_at else None,
        correlation_id=record.correlation_id,
        trace_id=record.trace_id,
        retry_policy={
            "base_seconds": policy.base_seconds,
            "exponent": policy.exponent,
            "max_seconds": policy.max_seconds,
        },
    )
    return data


SCHEMAS = (
    "found_0017_criar_abstracao_de_unit_of_work_persistence.json",
    "found_0018_definir_transactional_outbox_persistence.json",
)


@pytest.mark.parametrize("name", SCHEMAS)
def test_schema_requires_tenant_uuid_and_forbids_extras(name: str) -> None:
    schema = json.loads((PUBLIC / name).read_text())
    assert "tenant_id" in schema["required"]
    assert schema["properties"]["tenant_id"] == {"type": "string", "format": "uuid"}
    assert schema["additionalProperties"] is False


def test_outbox_message_dataclass_matches_found_0017_schema() -> None:
    validator = _validator(SCHEMAS[0])
    payload = _message_payload(message())
    assert list(validator.iter_errors(payload)) == []
    schema_fields = set(validator.schema["properties"])
    assert {f.name for f in fields(OutboxMessage)} == schema_fields
    missing_tenant = {k: v for k, v in payload.items() if k != "tenant_id"}
    assert list(validator.iter_errors(missing_tenant))
    assert list(validator.iter_errors({**payload, "tenant_id": "not-a-uuid"}))
    assert list(validator.iter_errors({**payload, "extra": 1}))
    with pytest.raises(FrozenInstanceError):
        message().tenant_id = TENANT_B  # type: ignore[misc]


def test_outbox_record_dataclass_matches_found_0018_schema() -> None:
    validator = _validator(SCHEMAS[1])
    policy = RetryPolicy()
    pending = OutboxRecord(
        message=message(),
        status="PENDING",
        attempt_count=0,
        max_attempts=policy.max_attempts,
        next_attempt_at=NOW,
        correlation_id="corr-1",
        trace_id="trace-1",
    )
    published = pending.published(NOW)
    for record in (pending, published):
        assert list(validator.iter_errors(_record_payload(record, policy))) == []
    payload = _record_payload(pending, policy)
    assert list(validator.iter_errors({k: v for k, v in payload.items() if k != "tenant_id"}))
    assert list(validator.iter_errors({**payload, "tenant_id": "not-a-uuid"}))
    assert list(validator.iter_errors({**payload, "extra": 1}))
    assert list(validator.iter_errors({**payload, "status": "PUBLISHED", "published_at": None}))
    with pytest.raises(FrozenInstanceError):
        pending.status = "FAILED"  # type: ignore[misc]
