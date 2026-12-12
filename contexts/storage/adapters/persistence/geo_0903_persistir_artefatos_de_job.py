"""GEO-0903: PostgreSQL registry of job artifacts (tenant_local.job_artifact), append-only.

Every read and write is scoped by tenant_id. No UPDATE, no DELETE and no DDL: the runtime role
only holds SELECT and INSERT on the table.
"""

from collections.abc import Iterator
from contextlib import AbstractContextManager
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactTombstoneRecord,
)
from contexts.storage.domain.retention import Provenance

TENANT = "local"
_COLUMNS = (
    "artifact_id, tenant_id, project_id, job_id, role, artifact_type, storage_uri, sha256, "
    "size_bytes, media_type, classification, created_at"
)
_TOMBSTONE_COLUMNS = (
    "artifact_id, tenant_id, project_id, job_id, role, sha256, metadata_hash, retention_class, "
    "reason, audit_reference, created_at, deleted_at, provenance_actor, recorded_at"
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


def _tombstone_from_row(row: Any) -> JobArtifactTombstoneRecord:
    return JobArtifactTombstoneRecord(
        artifact_id=UUID(str(row[0])),
        tenant_id=UUID(str(row[1])),
        project_id=UUID(str(row[2])),
        job_id=UUID(str(row[3])),
        role=row[4],
        sha256=row[5],
        metadata_hash=row[6],
        retention_class=row[7],
        reason=row[8],
        audit_reference=row[9],
        created_at=row[10],
        deleted_at=row[11],
        provenance=Provenance(row[12], "geo-0901", row[13]),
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

    def find_project_artifacts(
        self, tenant_id: UUID, project_id: UUID, artifact_ids: tuple[UUID, UUID]
    ) -> list[JobArtifactRecord]:
        return list(
            self._select(
                "project_id = %s AND artifact_id = ANY(%s)"
                " AND NOT EXISTS (SELECT 1 FROM job_artifact_tombstone AS tombstone"
                " WHERE tombstone.tenant_id = job_artifact.tenant_id"
                " AND tombstone.artifact_id = job_artifact.artifact_id)",
                (tenant_id, project_id, list(artifact_ids)),
            )
        )

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        return list(self._select("job_id = %s", (tenant_id, job_id)))

    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]:
        return list(self._select("project_id = %s", (tenant_id, project_id)))

    def list_created_before(
        self,
        tenant_id: UUID,
        cutoff: datetime,
        limit: int,
        *,
        exclude_tombstones: bool = False,
        after: tuple[datetime, UUID] | None = None,
    ) -> list[JobArtifactRecord]:
        where = "created_at < %s"
        params: tuple[Any, ...] = (tenant_id, cutoff)
        if exclude_tombstones:
            where += (
                " AND NOT EXISTS (SELECT 1 FROM job_artifact_tombstone AS tombstone "
                "WHERE tombstone.tenant_id = job_artifact.tenant_id "
                "AND tombstone.artifact_id = job_artifact.artifact_id)"
            )
        if after is not None:
            where += " AND (created_at, artifact_id) > (%s, %s)"
            params += after
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                f"SELECT {_COLUMNS} FROM job_artifact WHERE tenant_id = %s AND {where} "
                "ORDER BY created_at, artifact_id LIMIT %s",
                (*params, limit),
            ).fetchall()
        return [_from_row(row) for row in rows]

    def insert_tombstone(self, record: JobArtifactTombstoneRecord) -> JobArtifactTombstoneRecord:
        with self._transactions.transaction(TENANT) as connection:
            row = connection.execute(
                f"INSERT INTO job_artifact_tombstone ({_TOMBSTONE_COLUMNS}, state) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (artifact_id, state) DO NOTHING "
                f"RETURNING {_TOMBSTONE_COLUMNS}",
                (
                    record.artifact_id,
                    record.tenant_id,
                    record.project_id,
                    record.job_id,
                    record.role,
                    record.sha256,
                    record.metadata_hash,
                    record.retention_class,
                    record.reason,
                    record.audit_reference,
                    record.created_at,
                    record.deleted_at,
                    record.provenance.actor,
                    record.provenance.recorded_at,
                    record.state,
                ),
            ).fetchone()
            if row is None:
                row = connection.execute(
                    f"SELECT {_TOMBSTONE_COLUMNS} FROM job_artifact_tombstone "
                    "WHERE tenant_id = %s AND artifact_id = %s AND state = %s",
                    (record.tenant_id, record.artifact_id, record.state),
                ).fetchone()
            if row is None:
                raise ValueError("conflicting tombstone scope")
            return _tombstone_from_row(row)

    def list_tombstoned_ids(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        if not artifact_ids:
            return set()
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                "SELECT artifact_id FROM job_artifact_tombstone "
                "WHERE tenant_id = %s AND artifact_id = ANY(%s) AND state = 'DELETED'",
                (tenant_id, artifact_ids),
            ).fetchall()
        return {UUID(str(row[0])) for row in rows}

    def list_ids_with_tombstone(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        if not artifact_ids:
            return set()
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                "SELECT artifact_id FROM job_artifact_tombstone "
                "WHERE tenant_id = %s AND artifact_id = ANY(%s)",
                (tenant_id, artifact_ids),
            ).fetchall()
        return {UUID(str(row[0])) for row in rows}

    def list_pending_tombstones(
        self,
        tenant_id: UUID,
        limit: int,
        *,
        project_id: UUID | None = None,
        created_before: datetime | None = None,
    ) -> list[JobArtifactTombstoneRecord]:
        where = "tenant_id = %s AND state = 'PENDING'"
        params: tuple[Any, ...] = (tenant_id,)
        if project_id is not None:
            where += " AND project_id = %s"
            params += (project_id,)
        if created_before is not None:
            where += " AND created_at < %s"
            params += (created_before,)
        with self._transactions.transaction(TENANT) as connection:
            rows = connection.execute(
                f"SELECT {_TOMBSTONE_COLUMNS} FROM job_artifact_tombstone AS pending "
                f"WHERE {where} AND NOT EXISTS (SELECT 1 FROM job_artifact_tombstone AS done "
                "WHERE done.tenant_id = pending.tenant_id "
                "AND done.artifact_id = pending.artifact_id AND done.state = 'DELETED') "
                "ORDER BY recorded_at, artifact_id LIMIT %s",
                (*params, limit),
            ).fetchall()
        return [_tombstone_from_row(row) for row in rows]
