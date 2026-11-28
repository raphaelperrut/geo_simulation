"""Forward scoped EditJob commands through local outbound ports."""

from contexts.editing.application.ports import (
    AnalysisCommands,
    EditJobCommand,
    SegmentationCommands,
)
from contexts.editing.domain.edit_job import EditJob


class EditJobService:
    def __init__(self, analysis: AnalysisCommands, segmentation: SegmentationCommands) -> None:
        self._analysis = analysis
        self._segmentation = segmentation

    def analyze(self, job: EditJob) -> None:
        self._analysis.analyze(_command_for(job))

    def segment(self, job: EditJob) -> None:
        self._segmentation.segment(_command_for(job))

    def vectorize(self, job: EditJob) -> None:
        self._segmentation.vectorize(_command_for(job))


def _command_for(job: EditJob) -> EditJobCommand:
    return EditJobCommand(
        edit_job_id=job.edit_job_id,
        tenant_id=job.tenant_id,
        organization_id=job.organization_id,
        project_id=job.project_id,
    )
