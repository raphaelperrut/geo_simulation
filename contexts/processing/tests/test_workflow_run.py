"""FOUND-0019: WorkflowRun/Operation invariants, immutability and persistence contract."""

import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.workflow_run import (
    OPERATION_STATES,
    WORKFLOW_RUN_STATES,
    Operation,
    WorkflowRun,
    assert_operations_belong_to,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)


def uid(n: int) -> UUID:
    return UUID(f"00000000-0000-7000-8000-{n:012d}")


def run(**changes: object) -> WorkflowRun:
    values = dict(
        workflow_run_id=uid(1),
        tenant_id=uid(2),
        organization_id=uid(3),
        project_id=uid(4),
        state="PENDING",
        idempotency_key="idem-1",
        correlation_id="corr-1",
        created_by=uid(5),
        created_at=NOW,
        updated_at=NOW,
    )
    values.update(changes)
    return WorkflowRun(**values)  # type: ignore[arg-type]


def op(**changes: object) -> Operation:
    values = dict(
        operation_id=uid(6),
        workflow_run_id=uid(1),
        tenant_id=uid(2),
        organization_id=uid(3),
        project_id=uid(4),
        operation_type="image_edit",
        sequence=0,
        state="PLANNED",
        input_artifact_ids=("art-1",),
        expected_output_types=("OVERLAY_COG",),
        created_at=NOW,
        updated_at=NOW,
    )
    values.update(changes)
    return Operation(**values)  # type: ignore[arg-type]


def test_contract_examples() -> None:
    schema = json.loads(
        (PUBLIC / "found_0019_modelar_workflowrun_e_operation_persistence.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((PUBLIC / "examples/valid/found-0019.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0019.json").read_text())
    assert not list(validator.iter_errors(valid))
    assert list(validator.iter_errors(invalid))
    assert list(validator.iter_errors({**valid, "extra": 1}))
    uuid_v4 = "00000000-0000-4000-8000-000000000001"
    assert list(
        validator.iter_errors(
            {**valid, "workflow_run": {**valid["workflow_run"], "tenant_id": uuid_v4}}
        )
    )


def test_states_match_normative_contract() -> None:
    schema = json.loads((PUBLIC / "schemas/workflow-execution.schema.json").read_text())
    props = schema["properties"]
    assert set(props["state"]["enum"]) == WORKFLOW_RUN_STATES
    assert set(props["operations"]["items"]["properties"]["state"]["enum"]) == OPERATION_STATES


def test_entities_are_immutable() -> None:
    with pytest.raises(FrozenInstanceError):
        run().state = "RUNNING"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        op().version = 9  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    [
        {"workflow_run_id": UUID(int=1)},
        {"tenant_id": UUID(int=2)},
        {"state": "QUEUED"},
        {"idempotency_key": " "},
        {"created_at": datetime(2026, 1, 1)},
        {"updated_at": NOW - timedelta(seconds=1)},
        {"version": 0},
        {"project_id": UUID(int=4)},
    ],
)
def test_run_invariants(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        run(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"state": "QUEUED"},
        {"sequence": -1},
        {"operation_type": ""},
        {"organization_id": UUID(int=3)},
    ],
)
def test_operation_invariants(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        op(**changes)


def test_project_is_optional() -> None:
    assert run(project_id=None).project_id is None


def test_transition_bumps_version_and_blocks_terminal() -> None:
    later = NOW + timedelta(seconds=1)
    running = run().transition("RUNNING", later)
    assert (running.version, running.updated_at, running.created_at) == (2, later, NOW)
    done = running.transition("SUCCEEDED", later)
    with pytest.raises(ValueError):
        done.transition("RUNNING", later)
    with pytest.raises(ValueError):
        op(state="SKIPPED").transition("READY", later)
    assert op().transition("READY", later).version == 2


def test_operations_scope_and_sequence() -> None:
    assert_operations_belong_to(run(), (op(), op(operation_id=uid(7), sequence=1)))
    with pytest.raises(ValueError):
        assert_operations_belong_to(run(), (op(tenant_id=uid(9)),))
    with pytest.raises(ValueError):
        assert_operations_belong_to(run(), (op(), op(operation_id=uid(7))))
