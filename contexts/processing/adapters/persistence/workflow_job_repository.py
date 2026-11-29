"""GEO-0203: WorkflowJob mapper over the existing tenant_local.run_registry (no parallel table).

The discriminator ``run_type = 'WORKFLOW_JOB'`` is applied to every read and write so other row
types can never be loaded as a WorkflowJob (anti type confusion). No DDL, no DELETE.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Protocol
from uuid import UUID

RunStatus = Literal["QUEUED", "RUNNING", "SUCCEEDED", "FAILED"]
RUN_STATUSES = frozenset({"QUEUED", "RUNNING", "SUCCEEDED", "FAILED"})
RUN_TYPE = "WORKFLOW_JOB"
_COLUMNS = "run_id, project_id, status, lineage"


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


@dataclass(frozen=True, slots=True)
class WorkflowJob:
    run_id: UUID
    project_id: UUID
    status: RunStatus
    lineage: str

    def __post_init__(self) -> None:
        if self.status not in RUN_STATUSES:
            raise ValueError("invalid run status")
        if not self.lineage.strip():
            raise ValueError("lineage must not be blank")


class WorkflowJobRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def save(self, job: WorkflowJob) -> None:
        self._pending.append(
            (
                f"INSERT INTO run_registry ({_COLUMNS}, run_type) VALUES (%s, %s, %s, %s, %s) "
                "ON CONFLICT (run_id) DO UPDATE "
                "SET status = excluded.status, updated_at = CURRENT_TIMESTAMP "
                "WHERE run_registry.run_type = excluded.run_type "
                "AND run_registry.project_id = excluded.project_id",
                (str(job.run_id), str(job.project_id), job.status, job.lineage, RUN_TYPE),
            )
        )
        self.flush()

    @staticmethod
    def _load(row: Any) -> WorkflowJob:
        return WorkflowJob(UUID(str(row[0])), UUID(str(row[1])), row[2], row[3])

    def by_id(self, run_id: UUID) -> WorkflowJob | None:
        self.flush()
        row = self._connection.execute(
            f"SELECT {_COLUMNS} FROM run_registry WHERE run_id = %s AND run_type = %s",
            (str(run_id), RUN_TYPE),
        ).fetchone()
        return self._load(row) if row else None

    get = by_id

    def find(self, *, project_id: UUID, status: RunStatus | None = None) -> list[WorkflowJob]:
        self.flush()
        query = f"SELECT {_COLUMNS} FROM run_registry WHERE project_id = %s AND run_type = %s"
        params: tuple[Any, ...] = (str(project_id), RUN_TYPE)
        if status is not None:
            query += " AND status = %s"
            params += (status,)
        rows = self._connection.execute(query + " ORDER BY created_at, run_id", params).fetchall()
        return [self._load(r) for r in rows]
