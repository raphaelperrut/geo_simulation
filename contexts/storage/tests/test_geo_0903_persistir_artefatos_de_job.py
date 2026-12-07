"""GEO-0903: job artifact service with fakes (no database, no disk)."""

from dataclasses import astuple, replace
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock
from uuid import UUID

import pytest

from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.application.geo_0901_expiracao_de_artefatos import (
    is_expired,
    parse_retention_days,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    ROLE_ARTIFACT_TYPES,
    JobArtifactPersistenceError,
    JobArtifactRecord,
    JobArtifactService,
    JobArtifactValidationError,
)
from contexts.storage.application.ports import ObjectStoreError, StagedObject, StoredObjectInfo

T1 = UUID("0192f3a0-0000-7000-8000-000000000001")
T2 = UUID("0192f3a0-0000-7000-8000-000000000002")
PROJECT = UUID("4f1d2c3b-5a6e-4b7c-8d9e-0a1b2c3d4e5f")  # real project ids are UUIDv4
JOB = UUID("0192f3a0-0000-7000-8000-0000000000aa")


class FakeStore:
    def __init__(self, *, fail_delete: bool = False) -> None:
        self.calls: list[str] = []
        self.objects: set[tuple[UUID, str]] = set()
        self.fail_delete = fail_delete

    def put_staged(self, tenant_id: UUID, data: bytes, **kwargs: object) -> StagedObject:
        self.calls.append("put_staged")
        return StagedObject(
            tenant_id,
            f"{tenant_id}/staging/{len(self.calls)}",
            "a" * 64,
            len(data),
            str(kwargs["declared_media_type"]),
            "b" * 64,
            str(kwargs["classification"]),
        )

    def promote(self, staged: StagedObject, *, expected_sha256: str) -> str:
        self.calls.append("promote")
        uri = f"artifact://bucket/{staged.tenant_id}/objects/{len(self.calls)}"
        self.objects.add((staged.tenant_id, uri))
        return uri

    def get_signed_url(self, tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str:
        raise ObjectStoreError("unsupported")

    def head(self, tenant_id: UUID, storage_uri: str) -> StoredObjectInfo:
        raise ObjectStoreError("unsupported")

    def delete(self, tenant_id: UUID, storage_uri: str) -> None:
        self.calls.append("delete")
        if self.fail_delete:
            raise ObjectStoreError("boom")
        self.objects.discard((tenant_id, storage_uri))


class FakeRepository:
    def __init__(self, *, fail: bool = False) -> None:
        self.rows: list[JobArtifactRecord] = []
        self.fail = fail

    def insert(self, record: JobArtifactRecord) -> None:
        if self.fail:
            raise RuntimeError("db down")
        self.rows.append(record)

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        return [r for r in self.rows if (r.tenant_id, r.job_id) == (tenant_id, job_id)]

    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]:
        return [r for r in self.rows if (r.tenant_id, r.project_id) == (tenant_id, project_id)]

    def list_created_before(
        self, tenant_id: UUID, cutoff: datetime, limit: int
    ) -> list[JobArtifactRecord]:
        raise AssertionError("the persistence service does not list artifacts by age")


def test_list_created_before_uses_a_tenant_scoped_bounded_select() -> None:
    fake = FakeRepository()
    persist(JobArtifactService(FakeStore(), fake))
    row = fake.rows[0]
    cutoff = row.created_at + timedelta(days=1)
    transactions = MagicMock()
    connection = transactions.transaction.return_value.__enter__.return_value
    connection.execute.return_value.fetchall.return_value = [astuple(row)]

    assert JobArtifactRepository(transactions).list_created_before(T1, cutoff, 2) == [row]
    transactions.transaction.assert_called_once_with("local")
    connection.execute.assert_called_once()
    sql, parameters = connection.execute.call_args.args
    assert sql.startswith("SELECT ")
    assert sql.endswith(
        "WHERE tenant_id = %s AND created_at < %s ORDER BY created_at, artifact_id LIMIT %s"
    )
    assert parameters == (T1, cutoff, 2)


@pytest.mark.parametrize(("value", "days"), [(None, 15), ("1", 1), ("365", 365), ("015", 15)])
def test_valid_retention_config(value: str | None, days: int) -> None:
    assert parse_retention_days(value) == days


@pytest.mark.parametrize("value", ["0", "-1", "+1", "366", "1.5", "0xF", "", " ", " 15", "１５"])
def test_invalid_retention_config(value: str) -> None:
    with pytest.raises(RuntimeError, match="GEO_JOB_ARTIFACT_RETENTION_DAYS.*1 a 365"):
        parse_retention_days(value)


def test_retention_is_strict_at_the_cutoff() -> None:
    now = datetime(2026, 12, 7, tzinfo=UTC)
    cutoff = now - timedelta(days=15)
    assert is_expired(cutoff - timedelta(microseconds=1), now, 15)
    assert not is_expired(cutoff, now, 15)
    assert not is_expired(cutoff + timedelta(microseconds=1), now, 15)


def persist(service: JobArtifactService, tenant: UUID = T1, role: str = "output") -> object:
    return service.persist_job_artifact(
        tenant, PROJECT, JOB, role, b"data", "image/png", "INTERNAL"
    )


def test_role_map_covers_seven_roles_and_five_types() -> None:
    assert set(ROLE_ARTIFACT_TYPES) == {
        "patch", "mask", "scribble", "prompt", "output", "overlay", "log"
    }  # fmt: skip
    assert set(ROLE_ARTIFACT_TYPES.values()) == {"GEOTIFF", "MASK", "PROMPT_BUNDLE", "COG", "LOG"}


def test_persists_with_uri_hash_and_size_from_the_store() -> None:
    store, repo = FakeStore(), FakeRepository()
    record = persist(JobArtifactService(store, repo), role="overlay")
    assert isinstance(record, JobArtifactRecord)
    assert (record.artifact_type, record.project_id, record.sha256, record.size_bytes) == (
        "COG", PROJECT, "a" * 64, 4
    )  # fmt: skip
    assert record.storage_uri.startswith("artifact://")
    assert repo.rows == [record]
    assert record.artifact_id.version == 7


def test_invalid_role_or_classification_fails_before_any_write() -> None:
    store, repo = FakeStore(), FakeRepository()
    service = JobArtifactService(store, repo)
    with pytest.raises(JobArtifactValidationError):
        persist(service, role="video")
    with pytest.raises(JobArtifactValidationError):
        service.persist_job_artifact(T1, PROJECT, JOB, "log", b"x", "text/plain", "SECRETISH")
    assert store.calls == [] and repo.rows == []


def test_row_failure_deletes_the_promoted_object() -> None:
    store, repo = FakeStore(), FakeRepository(fail=True)
    with pytest.raises(JobArtifactPersistenceError, match="removed"):
        persist(JobArtifactService(store, repo))
    assert store.calls == ["put_staged", "promote", "delete"]
    assert store.objects == set()


def test_failed_compensation_is_reported_clearly() -> None:
    store, repo = FakeStore(fail_delete=True), FakeRepository(fail=True)
    with pytest.raises(JobArtifactPersistenceError, match="cleanup"):
        persist(JobArtifactService(store, repo))


def test_listing_is_isolated_by_tenant() -> None:
    store, repo = FakeStore(), FakeRepository()
    service = JobArtifactService(store, repo)
    persist(service, T1)
    persist(service, T2, role="log")
    assert [r.role for r in service.list_job_artifacts(T1, JOB)] == ["output"]
    assert [r.role for r in service.list_job_artifacts(T2, JOB)] == ["log"]
    assert service.list_job_artifacts(UUID(int=0), JOB) == []
    assert replace(repo.rows[0], tenant_id=T2) != repo.rows[1]
