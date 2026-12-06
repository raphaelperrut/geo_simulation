"""GEO-0901: PostgreSQL repository of tenant_local.processing_job (authoritative job state).

Every read and write is scoped by tenant_id; updates are compare-and-set on ``version`` so a
stale writer gets JobVersionConflictError instead of overwriting. State changes are validated
by the FOUND-0022 state machine in the application layer. No DDL and no DELETE.
"""

import json
from collections.abc import Iterator
from contextlib import AbstractContextManager
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.processing.adapters.persistence.geo_0902_lifecycle_de_editjob import (
    Connection,
    JobTransition,
    append_transition,
    read_transitions,
)
from contexts.processing.application.geo_0901_job_service import (
    JobRecord,
    JobVersionConflictError,
)
from contexts.processing.domain.job import Job, JobState

TENANT = "local"
_COLUMNS = (
    "job_id, operation_id, tenant_id, organization_id, project_id, job_type, queue, state, "
    "progress_phase, completion_disposition, idempotency_key, operation_fingerprint, input_hash, "
    "version, attempts, max_attempts, timeout_seconds, worker_id, lease_expires_at, error_code, "
    "created_at, updated_at, payload"
)


class Transactions(Protocol):
    def transaction(self, tenant: str) -> AbstractContextManager[Connection]: ...


def _from_row(row: Any) -> JobRecord:
    job = Job(
        job_id=UUID(str(row[0])),
        operation_id=UUID(str(row[1])),
        tenant_id=UUID(str(row[2])),
        organization_id=UUID(str(row[3])),
        project_id=UUID(str(row[4])) if row[4] is not None else None,
        state=row[7],
        idempotency_key=row[10],
        operation_fingerprint=row[11],
        input_hash=row[12],
        created_at=row[20],
        updated_at=row[21],
        queue=row[6],
        version=row[13],
    )
    return JobRecord(
        job=job,
        job_type=row[5],
        queue=row[6],
        progress_phase=row[8],
        completion_disposition=row[9],
        attempts=row[14],
        max_attempts=row[15],
        timeout_seconds=row[16],
        worker_id=row[17],
        lease_expires_at=row[18],
        error_code=row[19],
        payload=row[22],
    )


def _uuid(value: UUID | None) -> str | None:
    return str(value) if value is not None else None


class ProcessingJobRepository:
    def __init__(self, transactions: Transactions) -> None:
        self._transactions = transactions

    def _rows(self, query: str, params: tuple[Any, ...]) -> Iterator[JobRecord]:
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(query, params).fetchall()
        return iter([_from_row(row) for row in rows])

    def insert(self, record: JobRecord) -> None:
        job = record.job
        try:
            payload = json.dumps(record.payload, allow_nan=False)
        except (TypeError, ValueError, RecursionError):
            raise ValueError("invalid job payload") from None
        with self._transactions.transaction(TENANT) as connection:
            connection.execute(
                f"INSERT INTO processing_job ({_COLUMNS}) VALUES "
                "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                "%s, %s, %s, %s::jsonb)",
                (
                    str(job.job_id),
                    str(job.operation_id),
                    str(job.tenant_id),
                    str(job.organization_id),
                    _uuid(job.project_id),
                    record.job_type,
                    record.queue,
                    job.state,
                    record.progress_phase,
                    record.completion_disposition,
                    job.idempotency_key,
                    job.operation_fingerprint,
                    job.input_hash,
                    job.version,
                    record.attempts,
                    record.max_attempts,
                    record.timeout_seconds,
                    record.worker_id,
                    record.lease_expires_at,
                    record.error_code,
                    job.created_at,
                    job.updated_at,
                    payload,
                ),
            )

    def get(self, tenant_id: UUID, job_id: UUID) -> JobRecord | None:
        found = list(
            self._rows(
                f"SELECT {_COLUMNS} FROM processing_job WHERE tenant_id = %s AND job_id = %s",
                (str(tenant_id), str(job_id)),
            )
        )
        return found[0] if found else None

    def find_by_idempotency_key(self, tenant_id: UUID, idempotency_key: str) -> JobRecord | None:
        found = list(
            self._rows(
                f"SELECT {_COLUMNS} FROM processing_job "
                "WHERE tenant_id = %s AND idempotency_key = %s",
                (str(tenant_id), idempotency_key),
            )
        )
        return found[0] if found else None

    def save(self, record: JobRecord, expected_version: int) -> None:
        with self._transactions.transaction(TENANT) as connection:
            self._update(connection, record, expected_version)

    def save_transition(
        self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
    ) -> None:
        with self._transactions.transaction(TENANT) as connection:
            self._update(connection, record, expected_version)
            append_transition(connection, record, from_state, reason)

    def list_transitions(self, tenant_id: UUID, job_id: UUID) -> list[JobTransition]:
        with self._transactions.transaction(TENANT) as connection:
            return read_transitions(connection, tenant_id, job_id)

    def _update(self, connection: Connection, record: JobRecord, expected_version: int) -> None:
        job = record.job
        cursor = connection.execute(
            "UPDATE processing_job SET state = %s, progress_phase = %s, "
            "completion_disposition = %s, version = %s, attempts = %s, worker_id = %s, "
            "lease_expires_at = %s, error_code = %s, updated_at = %s "
            "WHERE tenant_id = %s AND job_id = %s AND version = %s",
            (
                job.state,
                record.progress_phase,
                record.completion_disposition,
                job.version,
                record.attempts,
                record.worker_id,
                record.lease_expires_at,
                record.error_code,
                job.updated_at,
                str(job.tenant_id),
                str(job.job_id),
                expected_version,
            ),
        )
        if cursor.rowcount != 1:
            raise JobVersionConflictError("job changed concurrently or does not exist")

    def list_lease_expired(self, now: datetime) -> list[JobRecord]:
        """Maintenance sweep across tenants: only rows holding an expired lease."""
        return list(
            self._rows(
                f"SELECT {_COLUMNS} FROM processing_job "
                "WHERE state IN ('RUNNING', 'CANCEL_REQUESTED') "
                "AND lease_expires_at IS NOT NULL AND lease_expires_at <= %s "
                "ORDER BY lease_expires_at, job_id",
                (now,),
            )
        )

    def list_stalled(
        self, states: tuple[str, ...], older_than: datetime, limit: int
    ) -> list[JobRecord]:
        """Maintenance sweep across tenants: only stalled PENDING/QUEUED rows."""
        allowed = [state for state in states if state in ("PENDING", "QUEUED")]
        if not allowed or limit < 1:
            return []
        marks = ", ".join(["%s"] * len(allowed))
        return list(
            self._rows(
                f"SELECT {_COLUMNS} FROM processing_job "
                f"WHERE state IN ({marks}) AND updated_at <= %s "
                "ORDER BY updated_at, job_id LIMIT %s",
                (*allowed, older_than, limit),
            )
        )
