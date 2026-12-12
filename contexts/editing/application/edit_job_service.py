"""Forward scoped EditJob commands through local outbound ports."""

from collections.abc import Callable
from typing import Protocol
from uuid import UUID

from contexts.editing.application.geo_1203_quick_edit import (
    CrossTenantInputError,
    QuickEditRequest,
    QuickEditSession,
)
from contexts.editing.application.ports import (
    AnalysisCommands,
    EditJobCommand,
    SegmentationCommands,
)
from contexts.editing.domain.edit_job import EditJob


class QuickEditCommands(Protocol):
    def submit(self, request: QuickEditRequest) -> QuickEditSession: ...


class EditJobService:
    def __init__(
        self,
        analysis: AnalysisCommands,
        segmentation: SegmentationCommands,
        quick_edit: QuickEditCommands | None = None,
        tenant_slug_for: Callable[[UUID], str | None] | None = None,
    ) -> None:
        # Maps the job tenant UUID to the tenant slug used by Quick Edit (local, dev-local).
        self._tenant_slug_for = tenant_slug_for
        self._analysis = analysis
        self._segmentation = segmentation
        self._quick_edit = quick_edit

    def analyze(self, job: EditJob) -> None:
        self._analysis.analyze(_command_for(job))

    def segment(self, job: EditJob) -> None:
        self._segmentation.segment(_command_for(job))

    def vectorize(self, job: EditJob) -> None:
        self._segmentation.vectorize(_command_for(job))

    def quick_edit(self, job: EditJob, request: QuickEditRequest) -> QuickEditSession:
        """GEO-1203: run Quick Edit inside the existing job flow (no scheduler of its own)."""
        if self._quick_edit is None:
            raise RuntimeError("quick edit is not configured for this worker")
        if request.project_id != str(job.project_id) or request.organization_id != str(
            job.organization_id
        ):
            raise CrossTenantInputError("request does not belong to the job scope")
        # Tenant barrier at the job boundary; fail closed when the mapping is missing/unknown.
        if (
            self._tenant_slug_for is None
            or self._tenant_slug_for(job.tenant_id) != request.tenant_id
        ):
            raise CrossTenantInputError("request tenant does not match the job tenant")
        return self._quick_edit.submit(request)


def _command_for(job: EditJob) -> EditJobCommand:
    return EditJobCommand(
        edit_job_id=job.edit_job_id,
        tenant_id=job.tenant_id,
        organization_id=job.organization_id,
        project_id=job.project_id,
    )
