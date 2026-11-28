"""Versioned facts emitted by EditJob transitions."""

from dataclasses import dataclass
from typing import ClassVar
from uuid import UUID

from contexts.editing.domain.edit_job_state_machine import EditJobStatus


@dataclass(frozen=True, slots=True)
class EditJobStatusChanged:
    event_type: ClassVar[str] = "EditJobStatusChanged.v1"
    edit_job_id: UUID
    edit_session_id: str
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID
    previous_status: EditJobStatus
    status: EditJobStatus
    version: int
