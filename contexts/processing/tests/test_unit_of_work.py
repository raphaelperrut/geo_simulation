"""FOUND-0017: outbox contract, immutability and idempotent post-commit dispatch."""

import json
from collections.abc import Sequence
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.unit_of_work import (
    OperationRecord,
    OutboxDispatcher,
    OutboxMessage,
)

ROOT = Path(__file__).resolve().parents[3]
PUBLIC = ROOT / "contexts/processing/contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)


def message(**changes: object) -> OutboxMessage:
    values = dict(
        message_id=UUID(int=1),
        tenant_id=UUID(int=2),
        aggregate_type="Job",
        aggregate_id=UUID(int=3),
        event_type="processing.job.queued",
        schema_version="1.0.0",
        payload="{}",
        occurred_at=NOW,
        idempotency_key="job-3-queued-1",
    )
    values.update(changes)
    return OutboxMessage(**values)  # type: ignore[arg-type]


def test_contract_examples() -> None:
    schema = json.loads(
        (PUBLIC / "found_0017_criar_abstracao_de_unit_of_work_persistence.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((PUBLIC / "examples/valid/found-0017.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0017.json").read_text())
    assert not list(validator.iter_errors(valid))
    assert list(validator.iter_errors(invalid))
    assert list(validator.iter_errors({**valid, "tenant_id": "not-a-uuid"}))
    assert list(validator.iter_errors({**valid, "extra": 1}))


def test_message_is_immutable() -> None:
    item = message()
    with pytest.raises(FrozenInstanceError):
        item.payload = "{}"  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    [
        {"aggregate_type": "Asset"},
        {"event_type": " "},
        {"idempotency_key": ""},
        {"occurred_at": datetime(2026, 11, 16)},
    ],
)
def test_invalid_message(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        message(**changes)


def test_operation_record_invariants() -> None:
    OperationRecord(UUID(int=2), "WorkflowRun", UUID(int=3), "create", NOW)
    with pytest.raises(ValueError):
        OperationRecord(UUID(int=2), "WorkflowRun", UUID(int=3), "create", datetime(2026, 1, 1))


class FakeStore:
    def __init__(self, items: list[OutboxMessage]) -> None:
        self.items = items
        self.published: set[UUID] = set()

    def pending(self, limit: int) -> Sequence[OutboxMessage]:
        return [m for m in self.items if m.message_id not in self.published][:limit]

    def mark_published(self, message_id: UUID, published_at: datetime) -> None:
        assert published_at.tzinfo is not None
        self.published.add(message_id)


class FakePublisher:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[str] = []
        self.fail = fail

    def publish(self, item: OutboxMessage) -> None:
        if self.fail:
            raise RuntimeError("broker down")
        self.sent.append(item.idempotency_key)


def test_dispatcher_is_idempotent_and_reconcilable() -> None:
    store = FakeStore([message()])
    broken = FakePublisher(fail=True)
    with pytest.raises(RuntimeError):
        OutboxDispatcher(store, broken).dispatch()
    assert store.pending(10)  # still pending after failure
    publisher = FakePublisher()
    dispatcher = OutboxDispatcher(store, publisher)
    assert dispatcher.dispatch() == 1
    assert dispatcher.dispatch() == 0
    assert publisher.sent == ["job-3-queued-1"]
    with pytest.raises(ValueError):
        dispatcher.dispatch(0)
