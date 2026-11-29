"""GEO-0203: EditJob/EditOperation repository with a transactional outbox (runtime_role).

``save`` writes the aggregate and, when an event is given, its outbox row in the SAME
transaction. The hash covers a canonical payload (sorted keys); the consumer re-validates it
and marks the row processed atomically (UPDATE ... WHERE processed_at IS NULL: anti-replay).
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.editing.domain.edit_job import EditJob
from contexts.editing.domain.edit_job_events import EditJobStatusChanged
from contexts.editing.domain.edit_job_state_machine import EditJobStatus
from contexts.editing.domain.edit_operation import EditOperation, EditOperationKind
from contexts.editing.domain.errors import EditJobVersionConflictError

_COLUMNS = (
    "edit_job_id, edit_session_id, tenant_id, organization_id, project_id, operation_kind, "
    "status, version"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


class OutboxIntegrityError(RuntimeError):
    """The stored payload no longer matches its input_hash."""


def canonical_payload(event: EditJobStatusChanged) -> str:
    return json.dumps(
        {
            "edit_job_id": str(event.edit_job_id),
            "edit_session_id": event.edit_session_id,
            "event_type": event.event_type,
            "organization_id": str(event.organization_id),
            "previous_status": event.previous_status.value,
            "project_id": str(event.project_id),
            "status": event.status.value,
            "tenant_id": str(event.tenant_id),
            "version": event.version,
        },
        sort_keys=True,
        separators=(",", ":"),
    )


def input_hash(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class EditOperationRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...], bool]] = []
        self._expected_version = 0

    def _queue(self, query: str, params: tuple[Any, ...], *, must_change: bool = False) -> None:
        self._pending.append((query, params, must_change))

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params, must_change in pending:
            cursor = self._connection.execute(query, params)
            if must_change and cursor.rowcount != 1:
                raise EditJobVersionConflictError(self._expected_version, -1)

    def save(self, job: EditJob, event: EditJobStatusChanged | None = None) -> None:
        """Insert (version 1) or update with optimistic locking; outbox row in the same unit."""
        self._expected_version = job.version - 1
        if job.version == 1:
            self._queue(
                f"INSERT INTO edit_job ({_COLUMNS}) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (edit_job_id) DO NOTHING",
                (
                    str(job.edit_job_id),
                    job.edit_session_id,
                    str(job.tenant_id),
                    str(job.organization_id),
                    str(job.project_id),
                    job.operation.kind.value,
                    job.status.value,
                    job.version,
                ),
                must_change=True,
            )
        else:
            self._queue(
                "UPDATE edit_job SET status = %s, version = %s, updated_at = %s "
                "WHERE edit_job_id = %s AND version = %s AND tenant_id = %s",
                (
                    job.status.value,
                    job.version,
                    datetime.now(UTC).isoformat(),
                    str(job.edit_job_id),
                    job.version - 1,
                    str(job.tenant_id),
                ),
                must_change=True,
            )
        if event is not None:
            payload = canonical_payload(event)
            digest = input_hash(payload)
            self._queue(
                "INSERT INTO editing_outbox (event_id, edit_job_id, event_type, payload, "
                "input_hash) VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (
                    str(UUID(hex=digest[:32])),
                    str(event.edit_job_id),
                    event.event_type,
                    payload,
                    digest,
                ),
            )
        self.flush()

    def by_id(self, edit_job_id: UUID) -> EditJob | None:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM edit_job WHERE edit_job_id = %s", (str(edit_job_id),)
        ).fetchall()
        return self._load(rows[0]) if rows else None

    get = by_id

    def find(self, *, project_id: UUID, status: EditJobStatus | None = None) -> list[EditJob]:
        self.flush()
        query = f"SELECT {_COLUMNS} FROM edit_job WHERE project_id = %s"
        params: tuple[Any, ...] = (str(project_id),)
        if status is not None:
            query += " AND status = %s"
            params += (status.value,)
        rows = self._connection.execute(query + " ORDER BY edit_job_id", params).fetchall()
        return [self._load(r) for r in rows]

    @staticmethod
    def _load(row: Any) -> EditJob:
        job = EditJob(
            edit_job_id=UUID(str(row[0])),
            edit_session_id=row[1],
            tenant_id=UUID(str(row[2])),
            organization_id=UUID(str(row[3])),
            project_id=UUID(str(row[4])),
            operation=EditOperation(EditOperationKind(row[5])),
        )
        object.__setattr__(job, "status", EditJobStatus(row[6]))
        object.__setattr__(job, "version", int(row[7]))
        return job

    def pending_events(self) -> list[tuple[UUID, str, str]]:
        """Unprocessed outbox rows as (event_id, payload, input_hash)."""
        self.flush()
        rows = self._connection.execute(
            "SELECT event_id, payload, input_hash FROM editing_outbox "
            "WHERE processed_at IS NULL ORDER BY created_at, event_id"
        ).fetchall()
        return [(UUID(str(r[0])), r[1], r[2]) for r in rows]

    def mark_processed(self, event_id: UUID) -> bool:
        """Validate the hash, then claim the row once; False means it was already processed."""
        self.flush()
        row = self._connection.execute(
            "SELECT payload, input_hash FROM editing_outbox WHERE event_id = %s",
            (str(event_id),),
        ).fetchone()
        if row is None:
            return False
        if input_hash(row[0]) != row[1]:
            raise OutboxIntegrityError("outbox payload does not match its input_hash")
        cursor = self._connection.execute(
            "UPDATE editing_outbox SET processed_at = %s "
            "WHERE event_id = %s AND processed_at IS NULL",
            (datetime.now(UTC).isoformat(), str(event_id)),
        )
        return bool(cursor.rowcount == 1)
