import json
from collections.abc import Callable
from dataclasses import asdict, fields, replace
from pathlib import Path
from typing import cast
from unittest.mock import create_autospec
from uuid import UUID

import pytest

from contexts.editing.application.edit_job_service import EditJobService
from contexts.editing.application.ports import (
    AnalysisCommands,
    EditJobCommand,
    SegmentationCommands,
)
from contexts.editing.domain.edit_job import EditJob
from contexts.editing.domain.edit_job_events import EditJobStatusChanged
from contexts.editing.domain.edit_job_state_machine import EditJobStatus, require_transition
from contexts.editing.domain.edit_operation import EditOperation, EditOperationKind
from contexts.editing.domain.errors import (
    EditJobVersionConflictError,
    InvalidEditJobError,
    InvalidEditJobTransitionError,
)

pytestmark = pytest.mark.geo


@pytest.fixture
def job() -> EditJob:
    return EditJob(
        edit_job_id=UUID("018f1234-0000-7000-8000-000000000001"),
        edit_session_id="edit-session-1",
        tenant_id=UUID("018f1234-0000-7000-8000-000000000002"),
        organization_id=UUID("018f1234-0000-7000-8000-000000000003"),
        project_id=UUID("018f1234-0000-7000-8000-000000000004"),
        operation=EditOperation(EditOperationKind.RESHAPE),
    )


def test_job_acceptance_and_reversal_preserve_scope_and_emit_events(job: EditJob) -> None:
    assert job.status is EditJobStatus.DRAFT
    assert job.version == 1
    states = (EditJobStatus.READY, EditJobStatus.APPLIED, EditJobStatus.REVERTED)
    for target in states:
        updated, event = job.transition(target, expected_version=job.version)
        assert updated.status is target
        assert updated.version == job.version + 1
        assert replace(updated) == replace(job)
        assert event.event_type == "EditJobStatusChanged.v1"
        assert asdict(event) == {
            "edit_job_id": job.edit_job_id,
            "edit_session_id": job.edit_session_id,
            "tenant_id": job.tenant_id,
            "organization_id": job.organization_id,
            "project_id": job.project_id,
            "previous_status": job.status,
            "status": target,
            "version": updated.version,
        }
        assert job.status is not target
        job = updated


def test_invalid_or_stale_transition_preserves_job(job: EditJob) -> None:
    with pytest.raises(InvalidEditJobTransitionError):
        job.transition(EditJobStatus.APPLIED, expected_version=1)

    ready, _ = job.transition(EditJobStatus.READY, expected_version=1)
    with pytest.raises(EditJobVersionConflictError) as conflict:
        ready.transition(EditJobStatus.REJECTED, expected_version=1)
    assert conflict.value.current_version == 2
    assert ready.status is EditJobStatus.READY
    assert ready.version == 2

    rejected, event = ready.transition(EditJobStatus.REJECTED, expected_version=2)
    assert rejected.status is event.status is EditJobStatus.REJECTED
    with pytest.raises(InvalidEditJobTransitionError):
        rejected.transition(EditJobStatus.READY, expected_version=3)


@pytest.mark.parametrize("session_id", ["", " ", " session", "session ", object()])
def test_job_requires_an_opaque_session_id(job: EditJob, session_id: object) -> None:
    with pytest.raises(InvalidEditJobError, match="edit_session_id"):
        replace(job, edit_session_id=cast(str, session_id))


@pytest.mark.parametrize(
    ("field", "replace_id"),
    [
        ("edit_job_id", lambda job: replace(job, edit_job_id=UUID(int=0))),
        ("tenant_id", lambda job: replace(job, tenant_id=UUID(int=0))),
        ("organization_id", lambda job: replace(job, organization_id=UUID(int=0))),
        ("project_id", lambda job: replace(job, project_id=UUID(int=0))),
    ],
)
def test_job_requires_uuid7_for_identity_and_scope(
    job: EditJob, field: str, replace_id: Callable[[EditJob], EditJob]
) -> None:
    with pytest.raises(InvalidEditJobError, match=field):
        replace_id(job)


def test_job_requires_an_edit_operation(job: EditJob) -> None:
    with pytest.raises(InvalidEditJobError, match="operation"):
        replace(job, operation=cast(EditOperation, "RESHAPE"))


def test_outbound_ports_receive_only_scoped_ids(job: EditJob) -> None:
    analysis = create_autospec(AnalysisCommands, instance=True, spec_set=True)
    segmentation = create_autospec(SegmentationCommands, instance=True, spec_set=True)
    service = EditJobService(analysis, segmentation)
    command = EditJobCommand(job.edit_job_id, job.tenant_id, job.organization_id, job.project_id)

    service.analyze(job)
    service.segment(job)
    service.vectorize(job)

    analysis.analyze.assert_called_once_with(command)
    segmentation.segment.assert_called_once_with(command)
    segmentation.vectorize.assert_called_once_with(command)
    assert job.status is EditJobStatus.DRAFT


def test_public_geo_contract_tracks_editing_model(job: EditJob) -> None:
    root = Path(__file__).resolve().parents[4]
    reference = json.loads(
        (root / "05-contracts/reference/geo_0104_editjob_contract.json").read_text(encoding="utf-8")
    )
    contract = json.loads((root / reference["contract_path"]).read_text(encoding="utf-8"))
    models = contract["models"]
    lifecycle = contract["lifecycle"]

    assert reference["contract_id"] == contract["contract_id"]
    assert reference["version"] == contract["version"]
    assert models["EditOperation"]["fields"]["kind"]["enum"] == list(EditOperationKind)
    assert set(models["EditJob"]["fields"]) == {field.name for field in fields(EditJob)}
    assert models["EditJob"]["fields"]["status"]["enum"] == list(EditJobStatus)
    assert lifecycle["initial_status"] == job.status.value
    assert set(lifecycle["transitions"]) == set(EditJobStatus)
    for current in EditJobStatus:
        for target in EditJobStatus:
            if target.value in lifecycle["transitions"][current.value]:
                require_transition(current, target)
            else:
                with pytest.raises(InvalidEditJobTransitionError):
                    require_transition(current, target)
    assert contract["events"][EditJobStatusChanged.event_type]["fields"] == [
        field.name for field in fields(EditJobStatusChanged)
    ]
    assert contract["outbound_commands"]["payload"] == [
        field.name for field in fields(EditJobCommand)
    ]
    assert contract["outbound_commands"]["routing"] == {
        "analyze": {"consumer": "Analysis", "port": "AnalysisCommands"},
        "segment": {"consumer": "Segmentation", "port": "SegmentationCommands"},
        "vectorize": {"consumer": "Segmentation", "port": "SegmentationCommands"},
    }
