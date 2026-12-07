"""GEO-0903: PostgreSQL registry of job artifacts (tenant_local.job_artifact), append-only.

Every read and write is scoped by tenant_id. No UPDATE, no DELETE and no DDL: the runtime role
only holds SELECT and INSERT on the table.
"""

from collections.abc import Iterator
from contextlib import AbstractContextManager
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord

TENANT = "local"
_COLUMNS = (
    "artifact_id, tenant_id, project_id, job_id, role, artifact_type, storage_uri, sha256, "
    "size_bytes, media_type, classification, created_at"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


class Transactions(Protocol):
    def transaction(self, tenant: str) -> AbstractContextManager[Connection]: ...


def _from_row(row: Any) -> JobArtifactRecord:
    return JobArtifactRecord(
        artifact_id=UUID(str(row[0])),
        tenant_id=UUID(str(row[1])),
        project_id=UUID(str(row[2])),
        job_id=UUID(str(row[3])),
        role=row[4],
        artifact_type=row[5],
        storage_uri=row[6],
        sha256=row[7],
        size_bytes=row[8],
        media_type=row[9],
        classification=row[10],
        created_at=row[11],
    )


class JobArtifactRepository:
    def __init__(self, transactions: Transactions) -> None:
        self._transactions = transactions

    def insert(self, record: JobArtifactRecord) -> None:
        with self._transactions.transaction(TENANT) as connection:
            connection.execute(
                f"INSERT INTO job_artifact ({_COLUMNS}) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    record.artifact_id,
                    record.tenant_id,
                    record.project_id,
                    record.job_id,
                    record.role,
                    record.artifact_type,
                    record.storage_uri,
                    record.sha256,
                    record.size_bytes,
                    record.media_type,
                    record.classification,
                    record.created_at,
                ),
            )

    def _select(self, where: str, params: tuple[Any, ...]) -> Iterator[JobArtifactRecord]:
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                f"SELECT {_COLUMNS} FROM job_artifact WHERE tenant_id = %s AND {where} "
                "ORDER BY created_at, artifact_id",
                params,
            ).fetchall()
        return iter([_from_row(row) for row in rows])

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        return list(self._select("job_id = %s", (tenant_id, job_id)))

    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]:
        return list(self._select("project_id = %s", (tenant_id, project_id)))

    def list_created_before(
        self, tenant_id: UUID, cutoff: datetime, limit: int
    ) -> list[JobArtifactRecord]:
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                f"SELECT {_COLUMNS} FROM job_artifact WHERE tenant_id = %s AND created_at < %s "
                "ORDER BY created_at, artifact_id LIMIT %s",
                (tenant_id, cutoff, limit),
            ).fetchall()
        return [_from_row(row) for row in rows]
