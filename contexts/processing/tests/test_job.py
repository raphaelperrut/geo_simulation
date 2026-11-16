"""FOUND-0020: Job/TaskAttempt invariants, immutability and persistence contract."""

import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.job import (
    JOB_STATES,
    TASK_ATTEMPT_STATES,
    Job,
    TaskAttempt,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)


def uid(n: int) -> UUID:
    return UUID(f"00000000-0000-7000-8000-{n:012d}")


def attempt(**changes: object) -> TaskAttempt:
    values = dict(
        task_attempt_id=uid(11),
        job_id=uid(10),
        tenant_id=uid(2),
        organization_id=uid(3),
        project_id=uid(4),
        attempt_number=1,
        state="RUNNING",
        created_at=NOW,
        updated_at=NOW,
        worker_id="worker-1",
        lease_expires_at=NOW + timedelta(minutes=5),
        started_at=NOW,
        progress_phase="EXECUTING",
    )
    values.update(changes)
    return TaskAttempt(**values)  # type: ignore[arg-type]


def job(**changes: object) -> Job:
    values = dict(
        job_id=uid(10),
        operation_id=uid(6),
        tenant_id=uid(2),
        organization_id=uid(3),
        project_id=uid(4),
        state="PENDING",
        idempotency_key="idem-1",
        operation_fingerprint="fingerprint-0000001",
        input_hash="a" * 64,
        created_at=NOW,
        updated_at=NOW,
    )
    values.update(changes)
    return Job(**values)  # type: ignore[arg-type]


def test_contract_examples() -> None:
    schema = json.loads(
        (PUBLIC / "found_0020_modelar_job_e_taskattempt_persistence.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((PUBLIC / "examples/valid/found-0020.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0020.json").read_text())
    assert not list(validator.iter_errors(valid))
    assert list(validator.iter_errors(invalid))
    assert list(validator.iter_errors({**valid, "extra": 1}))
    uuid_v4 = "00000000-0000-4000-8000-000000000001"
    assert list(validator.iter_errors({**valid, "job": {**valid["job"], "tenant_id": uuid_v4}}))


def test_states_match_shared_schema() -> None:
    schema = json.loads((PUBLIC / "schemas/workflow-execution.schema.json").read_text())
    job_props = schema["properties"]["jobs"]["items"]["properties"]
    assert set(job_props["state"]["enum"]) == JOB_STATES
    assert set(job_props["attempts"]["items"]["properties"]["state"]["enum"]) == (
        TASK_ATTEMPT_STATES
    )
    assert "LEASED" not in JOB_STATES


def test_entities_are_immutable() -> None:
    with pytest.raises(FrozenInstanceError):
        job().state = "RUNNING"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        attempt().version = 9  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    [
        {"job_id": UUID(int=1)},
        {"operation_id": UUID(int=1)},
        {"state": "LEASED"},
        {"idempotency_key": " "},
        {"input_hash": "xyz"},
        {"created_at": datetime(2026, 1, 1)},
        {"updated_at": NOW - timedelta(seconds=1)},
        {"version": 0},
        {"queue": " "},
    ],
)
def test_job_invariants(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        job(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"attempt_number": 0},
        {"state": "LEASED"},
        {"progress_phase": "DONE"},
        {"completion_disposition": "OTHER"},
        {"lease_expires_at": None},
        {"worker_id": None},
        {"started_at": NOW - timedelta(seconds=1)},
        {"output_artifact_ids": (" ",)},
        {"lease_expires_at": datetime(2026, 1, 1)},
    ],
)
def test_attempt_invariants(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        attempt(**changes)


def test_attempt_numbers_monotonic_unique_and_scoped() -> None:
    a1, a2 = attempt(), attempt(task_attempt_id=uid(12), attempt_number=2)
    assert len(job(attempts=(a1, a2)).attempts) == 2
    with pytest.raises(ValueError):
        job(attempts=(a1, attempt(task_attempt_id=uid(12))))
    with pytest.raises(ValueError):
        job(attempts=(a2,))
    with pytest.raises(ValueError):
        job(attempts=(attempt(tenant_id=uid(9)),))
    with pytest.raises(ValueError):
        job(attempts=(attempt(job_id=uid(99)),))


def test_retry_appends_attempt_and_keeps_job_state() -> None:
    later = NOW + timedelta(seconds=1)
    failed = attempt(
        state="FAILED",
        error_code="E_TIMEOUT",
        finished_at=later,
        worker_id=None,
        lease_expires_at=None,
    )
    j = job(state="RUNNING").record_attempt(failed, later)
    j = j.record_attempt(attempt(task_attempt_id=uid(12), attempt_number=2), later)
    assert [a.attempt_number for a in j.attempts] == [1, 2]
    assert (j.state, j.version) == ("RUNNING", 3)
    with pytest.raises(ValueError):
        job(state="FAILED").record_attempt(attempt(), later)


def test_transition_bumps_version_and_blocks_terminal() -> None:
    later = NOW + timedelta(seconds=1)
    running = job().transition("RUNNING", later)
    assert (running.version, running.updated_at, running.created_at) == (2, later, NOW)
    with pytest.raises(ValueError):
        running.transition("SUCCEEDED", later).transition("RUNNING", later)
    done = attempt().transition("SUCCEEDED", later)
    assert done.version == 2
    with pytest.raises(ValueError):
        attempt(state="CANCELLED", finished_at=NOW).transition("RUNNING", later)


def test_project_is_optional() -> None:
    assert job(project_id=None).project_id is None
