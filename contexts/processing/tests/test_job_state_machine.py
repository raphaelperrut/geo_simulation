"""FOUND-0022: transition map, audit, lease timeout, cancel token and CAS interaction."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.idempotency import (
    OutputPublication,
    StaleOutputPublicationError,
    promote_official_output,
)
from contexts.processing.domain.job import JOB_STATES, JOB_TERMINAL_STATES
from contexts.processing.domain.job_state_machine import (
    CANCEL_CHECKPOINTS,
    TRANSITIONS,
    CancelRequested,
    CancelToken,
    InvalidTransitionError,
    TransitionAudit,
    apply_timeout,
    is_leased,
    lease_expired,
    transition_attempt,
    transition_job,
)
from contexts.processing.domain.unit_of_work import OperationRecord, OutboxMessage
from contexts.processing.tests.test_job import attempt, job

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)
LATER = NOW + timedelta(minutes=10)
ALL_PAIRS = [(a, b) for a in sorted(JOB_STATES) for b in sorted(JOB_STATES)]
VALID = [(a, b) for a, b in ALL_PAIRS if b in TRANSITIONS[a]]
INVALID = [(a, b) for a, b in ALL_PAIRS if b not in TRANSITIONS[a]]


class Sink:
    def __init__(self) -> None:
        self.entries: list[TransitionAudit] = []

    def record(self, entry: TransitionAudit) -> None:
        self.entries.append(entry)


def extras(a: str, b: str) -> dict[str, object]:
    if (a, b) == ("CANCEL_REQUESTED", "CANCELLED"):
        return {"executor_confirmed": True}
    if (a, b) == ("CANCEL_REQUESTED", "SUCCEEDED"):
        return {"completion_disposition": "COMPLETED_AFTER_CANCEL_REQUEST"}
    return {}


def test_contract_examples_and_map_matches() -> None:
    schema = json.loads(
        (
            PUBLIC / "found_0022_definir_maquina_de_estados_e_cancelamento_persistence.json"
        ).read_text()
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((PUBLIC / "examples/valid/found-0022.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0022.json").read_text())
    assert not list(validator.iter_errors(valid))
    assert len(list(validator.iter_errors(invalid))) >= 5
    assert list(validator.iter_errors({**valid, "extra": 1}))
    assert {k: set(v) for k, v in valid["transition_map"].items()} == TRANSITIONS
    assert tuple(valid["cancel_checkpoints"]) == CANCEL_CHECKPOINTS


def test_map_is_exhaustive_and_terminals_final() -> None:
    assert set(TRANSITIONS) == JOB_STATES
    for state in JOB_TERMINAL_STATES:
        assert TRANSITIONS[state] == frozenset()
    for forbidden in ("CANCELLING", "LEASED", "COMPLETED_AFTER_CANCEL_REQUEST"):
        assert forbidden not in JOB_STATES


@pytest.mark.parametrize(("a", "b"), VALID)
def test_every_valid_transition(a: str, b: str) -> None:
    sink = Sink()
    moved = transition_job(job(state=a), b, NOW, sink, reason="test", **extras(a, b))  # type: ignore[arg-type]
    assert moved.state == b and moved.version == 2
    assert [(e.from_state, e.to_state, e.accepted) for e in sink.entries] == [(a, b, True)]
    att = transition_attempt(attempt(state=a), b, NOW, sink, reason="test", **extras(a, b))  # type: ignore[arg-type]
    assert att.state == b


@pytest.mark.parametrize(("a", "b"), INVALID)
def test_every_invalid_transition_rejected_and_audited(a: str, b: str) -> None:
    sink = Sink()
    original = job(state=a)
    with pytest.raises(InvalidTransitionError):
        transition_job(original, b, NOW, sink, reason="test", **extras(a, b))  # type: ignore[arg-type]
    assert original.state == a
    assert len(sink.entries) == 1 and not sink.entries[0].accepted
    with pytest.raises(InvalidTransitionError):
        transition_attempt(attempt(state=a), b, NOW, sink, reason="test", **extras(a, b))  # type: ignore[arg-type]
    assert len(sink.entries) == 2


def test_unknown_state_rejected_and_audited() -> None:
    sink = Sink()
    with pytest.raises(InvalidTransitionError):
        transition_job(job(state="RUNNING"), "CANCELLING", NOW, sink, reason="x")  # type: ignore[arg-type]
    assert not sink.entries[0].accepted


def test_cancel_does_not_declare_success_before_confirmation() -> None:
    sink = Sink()
    requested = job(state="CANCEL_REQUESTED")
    with pytest.raises(InvalidTransitionError):
        transition_job(requested, "CANCELLED", NOW, sink, reason="x")
    with pytest.raises(InvalidTransitionError):
        transition_job(requested, "SUCCEEDED", NOW, sink, reason="x")
    with pytest.raises(InvalidTransitionError):
        transition_job(
            requested, "SUCCEEDED", NOW, sink, reason="x", completion_disposition="NORMAL"
        )
    assert [e.accepted for e in sink.entries] == [False, False, False]


def test_completed_after_cancel_request_disposition() -> None:
    sink = Sink()
    att = transition_attempt(attempt(), "CANCEL_REQUESTED", NOW, sink, reason="user cancel")
    assert att.progress_phase == "CANCELLING" and att.state == "CANCEL_REQUESTED"
    done = transition_attempt(
        att,
        "SUCCEEDED",
        NOW,
        sink,
        reason="finished",
        completion_disposition="COMPLETED_AFTER_CANCEL_REQUEST",
    )
    assert done.completion_disposition == "COMPLETED_AFTER_CANCEL_REQUEST"
    assert sink.entries[-1].completion_disposition == "COMPLETED_AFTER_CANCEL_REQUEST"
    normal = transition_attempt(attempt(), "SUCCEEDED", NOW, sink, reason="ok")
    assert normal.completion_disposition == "NORMAL"
    with pytest.raises(InvalidTransitionError):  # disposition only valid after cancel request
        transition_attempt(
            attempt(),
            "SUCCEEDED",
            NOW,
            sink,
            reason="x",
            completion_disposition="COMPLETED_AFTER_CANCEL_REQUEST",
        )


def test_lease_is_derived_condition() -> None:
    running = attempt(lease_expires_at=NOW + timedelta(minutes=5))
    assert is_leased(running, NOW) and not lease_expired(running, NOW)
    assert not is_leased(running, LATER) and lease_expired(running, LATER)
    assert not is_leased(attempt(worker_id=None, lease_expires_at=None, state="QUEUED"), NOW)


def test_timeout_running_with_expired_lease() -> None:
    sink = Sink()
    run, att = job(state="RUNNING"), attempt()
    assert apply_timeout(run, att, att.lease_expires_at, NOW, sink) is run
    timed = apply_timeout(run, att, att.lease_expires_at, LATER, sink)
    assert timed.state == "TIMED_OUT" and sink.entries[-1].accepted
    with pytest.raises(InvalidTransitionError):  # terminal does not re-enter
        transition_job(timed, "RUNNING", LATER, sink, reason="x")


def test_timeout_queued_without_worker_only() -> None:
    sink = Sink()
    queued = job(state="QUEUED")
    idle = attempt(state="QUEUED", worker_id=None, lease_expires_at=None, started_at=None)
    deadline = NOW + timedelta(minutes=1)
    assert apply_timeout(queued, idle, deadline, NOW, sink) is queued
    assert apply_timeout(queued, idle, deadline, LATER, sink).state == "TIMED_OUT"
    assert apply_timeout(queued, attempt(), deadline, LATER, sink) is queued
    assert apply_timeout(queued, None, None, LATER, sink) is queued
    assert apply_timeout(job(state="BLOCKED"), None, deadline, LATER, sink).state == "BLOCKED"


@pytest.mark.parametrize("checkpoint", CANCEL_CHECKPOINTS)
def test_cancel_token_observed_at_each_checkpoint(checkpoint: str) -> None:
    assert len(CANCEL_CHECKPOINTS) == 6
    token = CancelToken()
    token.check(checkpoint)  # not requested: passes
    token.request()
    with pytest.raises(CancelRequested) as caught:
        token.check(checkpoint)
    assert caught.value.checkpoint == checkpoint
    assert token.observed == [checkpoint, checkpoint]


def test_cancel_token_pipeline_stops_at_first_checkpoint_after_request() -> None:
    token = CancelToken()
    ran: list[str] = []
    try:
        for step in CANCEL_CHECKPOINTS:
            token.check(step)
            ran.append(step)
            if step == "BEFORE_INFERENCE":
                token.request()  # monolithic inference keeps running; observed at next point
    except CancelRequested as exc:
        assert exc.checkpoint == "BETWEEN_TILES"
    assert ran == ["BEFORE_DOWNLOAD", "BEFORE_MODEL_LOAD", "BEFORE_INFERENCE"]
    with pytest.raises(ValueError):
        token.check("MIDDLE_OF_KERNEL")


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


def test_cancel_and_retry_never_overwrite_published_output() -> None:
    uid = lambda n: UUID(f"00000000-0000-7000-8000-{n:012d}")  # noqa: E731
    uow, sink = FakeUow(), Sink()
    published = promote_official_output(
        OutputPublication(uid(10), uid(2)),
        0,
        "artifact-1",
        uow,  # type: ignore[arg-type]
        uid(50),
        NOW,
    )
    # a late cancel request / retry path: state machine never touches publication
    requested = transition_job(job(state="RUNNING"), "CANCEL_REQUESTED", NOW, sink, reason="c")
    transition_job(
        requested,
        "SUCCEEDED",
        NOW,
        sink,
        reason="late",
        completion_disposition="COMPLETED_AFTER_CANCEL_REQUEST",
    )
    with pytest.raises(ValueError):  # another artifact (retry) cannot replace it
        promote_official_output(published, 1, "artifact-2", uow, uid(51), NOW)  # type: ignore[arg-type]
    with pytest.raises(StaleOutputPublicationError):
        promote_official_output(
            OutputPublication(uid(10), uid(2)),
            5,
            "artifact-3",
            uow,  # type: ignore[arg-type]
            uid(52),
            NOW,
        )
    assert published.official_output_artifact_id == "artifact-1"
    assert published.publication_version == 1 and len(uow.outbox.messages) == 1
