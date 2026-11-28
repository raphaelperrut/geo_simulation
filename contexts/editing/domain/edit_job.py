"""EditJob aggregate root for Editing decisions."""

from dataclasses import dataclass, field, replace
from uuid import UUID

from contexts.editing.domain.edit_job_events import EditJobStatusChanged
from contexts.editing.domain.edit_job_state_machine import EditJobStatus, require_transition
from contexts.editing.domain.edit_operation import EditOperation
from contexts.editing.domain.errors import EditJobVersionConflictError, InvalidEditJobError


@dataclass(frozen=True, slots=True)
class EditJob:
    edit_job_id: UUID
    edit_session_id: str
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID
    operation: EditOperation
    status: EditJobStatus = field(default=EditJobStatus.DRAFT, init=False)
    version: int = field(default=1, init=False)

    def __post_init__(self) -> None:
        for name, value in (
            ("edit_job_id", self.edit_job_id),
            ("tenant_id", self.tenant_id),
            ("organization_id", self.organization_id),
            ("project_id", self.project_id),
        ):
            if not isinstance(value, UUID) or value.version != 7:
                raise InvalidEditJobError(f"{name} must be a UUIDv7")
        if (
            not isinstance(self.edit_session_id, str)
            or not self.edit_session_id
            or self.edit_session_id != self.edit_session_id.strip()
        ):
            raise InvalidEditJobError("edit_session_id must be an opaque nonblank ID")
        if not isinstance(self.operation, EditOperation):
            raise InvalidEditJobError("operation must be an EditOperation")

    def transition(
        self, target: EditJobStatus, *, expected_version: int
    ) -> tuple["EditJob", EditJobStatusChanged]:
        if type(expected_version) is not int or expected_version != self.version:
            raise EditJobVersionConflictError(expected_version, self.version)
        require_transition(self.status, target)

        updated = replace(self)
        object.__setattr__(updated, "status", target)
        object.__setattr__(updated, "version", self.version + 1)
        event = EditJobStatusChanged(
            edit_job_id=updated.edit_job_id,
            edit_session_id=updated.edit_session_id,
            tenant_id=updated.tenant_id,
            organization_id=updated.organization_id,
            project_id=updated.project_id,
            previous_status=self.status,
            status=updated.status,
            version=updated.version,
        )
        return updated, event
