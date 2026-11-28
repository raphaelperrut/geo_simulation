"""FOUND-0021: idempotency/fingerprint semantics, dedup window, replay and output CAS."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.idempotency import (
    DedupKey,
    DedupPolicy,
    DedupRecord,
    DedupScope,
    OutputPublication,
    StaleOutputPublicationError,
    compute_input_hash,
    compute_operation_fingerprint,
    decide_dedup,
    next_attempt_number,
    normalize_idempotency_key,
    normalize_operation_fingerprint,
    promote_official_output,
    validate_input_hash,
)
from contexts.processing.domain.unit_of_work import OperationRecord, OutboxMessage

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)
POLICY = DedupPolicy(window_seconds=3600)


def uid(n: int) -> UUID:
    return UUID(f"00000000-0000-7000-8000-{n:012d}")


def scope(tenant: int = 2, project: int | None = 4) -> DedupScope:
    return DedupScope(uid(tenant), uid(3), uid(project) if project else None)


class FakeOutbox:
    def __init__(self) -> None:
        self.messages: list[OutboxMessage] = []

    def enqueue(self, message: OutboxMessage) -> None:
        self.messages.append(message)


class FakeUow:
    def __init__(self) -> None:
        self.outbox = FakeOutbox()
        self.records: list[OperationRecord] = []

    def register(self, record: OperationRecord) -> None:
        self.records.append(record)


def record(key: DedupKey, fp: str = "f" * 16, h: str = "a" * 64) -> DedupRecord:
    return DedupRecord.create(key, fp, h, uid(10), NOW, POLICY)


def test_contract_examples() -> None:
    schema = json.loads(
        (PUBLIC / "found_0021_definir_idempotencia_e_fingerprints_persistence.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((PUBLIC / "examples/valid/found-0021.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0021.json").read_text())
    assert not list(validator.iter_errors(valid))
    assert len(list(validator.iter_errors(invalid))) >= 5
    assert list(validator.iter_errors({**valid, "extra": 1}))


def test_key_normalization() -> None:
    assert normalize_idempotency_key("  idem-key-1 ") == "idem-key-1"
    assert normalize_idempotency_key("Idem-Key-1") != normalize_idempotency_key("idem-key-1")
    for bad in ("short", "has space-1234", " ", "tab\tkey-1234", "x" * 256):
        with pytest.raises(ValueError):
            normalize_idempotency_key(bad)
    assert normalize_operation_fingerprint(" ABCDEF0123456789 ") == "abcdef0123456789"
    with pytest.raises(ValueError):
        normalize_operation_fingerprint("short")


def test_input_hash_and_fingerprint_are_deterministic() -> None:
    h = compute_input_hash({"b": 1, "a": [1, 2]})
    assert h == compute_input_hash({"a": [1, 2], "b": 1})
    assert validate_input_hash(h) == h
    assert compute_operation_fingerprint("run", h) == compute_operation_fingerprint("run", h)
    assert compute_operation_fingerprint("run", h) != compute_operation_fingerprint("other", h)
    for bad in ("A" * 64, "a" * 63, "g" * 64):
        with pytest.raises(ValueError):
            validate_input_hash(bad)


def test_same_key_in_other_scope_does_not_collide() -> None:
    k1, k2 = DedupKey.of(scope(2), "idem-key-1"), DedupKey.of(scope(9), "idem-key-1")
    assert k1 != k2
    assert DedupKey.of(scope(2, None), "idem-key-1") != k1
    with pytest.raises(ValueError):
        decide_dedup(record(k1), k2, "f" * 16, "a" * 64, NOW)
    with pytest.raises(ValueError):
        DedupKey(scope(), " raw-key-1")


def test_dedup_new_replay_conflict_and_window() -> None:
    key = DedupKey.of(scope(), "idem-key-1")
    assert decide_dedup(None, key, "f" * 16, "a" * 64, NOW).outcome == "NEW"
    rec = record(key)
    replay = decide_dedup(rec, key, "F" * 16, "a" * 64, NOW + timedelta(seconds=10))
    assert (replay.outcome, replay.job_id, replay.emits_effects) == ("REPLAY", uid(10), False)
    conflict = decide_dedup(rec, key, "f" * 16, "b" * 64, NOW)
    assert (conflict.outcome, conflict.emits_effects) == ("CONFLICT", False)
    assert decide_dedup(rec, key, "e" * 16, "a" * 64, NOW).outcome == "CONFLICT"
    expired = decide_dedup(rec, key, "f" * 16, "a" * 64, NOW + timedelta(seconds=3600))
    assert expired.outcome == "NEW"


def test_policy_and_record_invariants() -> None:
    for bad in (0, -1):
        with pytest.raises(ValueError):
            DedupPolicy(window_seconds=bad)
    with pytest.raises(ValueError):
        DedupPolicy(replay_returns_original=False)
    key = DedupKey.of(scope(), "idem-key-1")
    with pytest.raises(ValueError):
        DedupRecord(key, "f" * 16, "a" * 64, uid(10), NOW, NOW)
    with pytest.raises(ValueError):
        DedupRecord(key, "SHORT", "a" * 64, uid(10), NOW, NOW + timedelta(1))


def test_cas_promotes_once_inside_uow_with_outbox() -> None:
    uow, empty = FakeUow(), OutputPublication(uid(10), uid(2))
    done = promote_official_output(empty, 0, "artifact-1", uow, uid(50), NOW)  # type: ignore[arg-type]
    assert (done.official_output_artifact_id, done.publication_version) == ("artifact-1", 1)
    assert len(uow.records) == 1 and len(uow.outbox.messages) == 1
    assert uow.outbox.messages[0].idempotency_key == f"output-published:{uid(10)}:1"


def test_cas_replay_does_not_duplicate_effects_or_change_artifact() -> None:
    uow = FakeUow()
    done = promote_official_output(
        OutputPublication(uid(10), uid(2)),
        0,
        "artifact-1",
        uow,  # type: ignore[arg-type]
        uid(50),
        NOW,
    )
    again = promote_official_output(done, 0, "artifact-1", uow, uid(51), NOW)  # type: ignore[arg-type]
    assert again is done
    assert len(uow.records) == 1 and len(uow.outbox.messages) == 1
    with pytest.raises(ValueError):
        promote_official_output(done, 1, "artifact-2", uow, uid(52), NOW)  # type: ignore[arg-type]
    assert len(uow.outbox.messages) == 1


def test_cas_stale_guard_is_rejected_without_effects() -> None:
    uow = FakeUow()
    with pytest.raises(StaleOutputPublicationError):
        promote_official_output(
            OutputPublication(uid(10), uid(2)),
            3,
            "artifact-1",
            uow,  # type: ignore[arg-type]
            uid(50),
            NOW,
        )
    assert not uow.records and not uow.outbox.messages


@pytest.mark.parametrize(
    "changes",
    [
        {"publication_version": -1},
        {"publication_version": 1},
        {"official_output_artifact_id": "a"},
        {"official_output_artifact_id": " ", "publication_version": 1},
        {"job_id": UUID(int=1)},
    ],
)
def test_output_publication_invariants(changes: dict[str, object]) -> None:
    values: dict[str, object] = {"job_id": uid(10), "tenant_id": uid(2)}
    values.update(changes)
    with pytest.raises(ValueError):
        OutputPublication(**values)  # type: ignore[arg-type]


def test_attempt_number_increments_from_one() -> None:
    assert next_attempt_number(()) == 1
    assert next_attempt_number((1, 2)) == 3
    with pytest.raises(ValueError):
        next_attempt_number((2,))
