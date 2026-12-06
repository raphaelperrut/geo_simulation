"""PostgreSQL history for committed Processing Job transitions."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.processing.application.geo_0901_job_service import JobRecord, new_uuid7
from contexts.processing.domain.job import JobState

_COLUMNS = (
    "transition_id, job_id, tenant_id, from_state, to_state, progress_phase, reason, version, at"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


@dataclass(frozen=True)
class JobTransition:
    transition_id: UUID
    job_id: UUID
    tenant_id: UUID
    from_state: JobState
    to_state: JobState
    progress_phase: str | None
    reason: str
    version: int
    at: datetime


def append_transition(
    connection: Connection, record: JobRecord, from_state: JobState, reason: str
) -> None:
    connection.execute(
        f"INSERT INTO processing_job_transition ({_COLUMNS}) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (
            new_uuid7(),
            record.job_id,
            record.tenant_id,
            from_state,
            record.state,
            record.progress_phase,
            reason,
            record.version,
            record.job.updated_at,
        ),
    )


def read_transitions(connection: Connection, tenant_id: UUID, job_id: UUID) -> list[JobTransition]:
    rows = connection.execute(
        f"SELECT {_COLUMNS} FROM processing_job_transition "
        "WHERE tenant_id = %s AND job_id = %s ORDER BY version",
        (tenant_id, job_id),
    ).fetchall()
    return [JobTransition(*row) for row in rows]
