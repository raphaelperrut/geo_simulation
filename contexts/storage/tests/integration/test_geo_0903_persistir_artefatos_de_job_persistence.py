"""GEO-0903 job artifacts: real PostgreSQL (runtime role) + LocalDiskObjectStore (CI only)."""

import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest

from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    ROLE_ARTIFACT_TYPES,
    JobArtifactService,
    _new_id,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap.geo_0202_configurar_postgresql_postgis import bootstrap

pytestmark = [
    pytest.mark.integration_database,
    pytest.mark.skipif(
        os.getenv("GEO0202_TEST_DATABASE") != "1",
        reason="NOT_EXECUTED: requires a dedicated PostGIS scaffold database",
    ),
]

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
LIMITS = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}))


@pytest.fixture
def repository() -> JobArtifactRepository:
    bootstrap()
    return JobArtifactRepository(TransactionManager(ConnectionFactory(TenantResolver())))


@pytest.fixture
def service(tmp_path: Path, repository: JobArtifactRepository) -> JobArtifactService:
    return JobArtifactService(LocalDiskObjectStore(tmp_path, LIMITS), repository)


def test_seven_roles_are_stored_and_listed_by_job(service: JobArtifactService) -> None:
    tenant, project, job = _new_id(), _new_id(), _new_id()
    for role in ROLE_ARTIFACT_TYPES:
        service.persist_job_artifact(tenant, project, job, role, PNG, "image/png", "INTERNAL")
    listed = service.list_job_artifacts(tenant, job)
    assert sorted(r.role for r in listed) == sorted(ROLE_ARTIFACT_TYPES)
    assert {r.role: r.artifact_type for r in listed} == ROLE_ARTIFACT_TYPES
    assert all(r.project_id == project and r.size_bytes == len(PNG) for r in listed)


def test_tenants_do_not_see_each_other(service: JobArtifactService) -> None:
    first, second, job = _new_id(), _new_id(), _new_id()
    service.persist_job_artifact(first, _new_id(), job, "mask", PNG, "image/png", "INTERNAL")
    assert service.list_job_artifacts(second, job) == []
    assert len(service.list_job_artifacts(first, job)) == 1
    assert isinstance(first, UUID)


def test_list_created_before_filters_orders_and_limits(
    service: JobArtifactService, repository: JobArtifactRepository
) -> None:
    tenant, foreign, project, job = _new_id(), _new_id(), _new_id(), _new_id()
    cutoff = datetime.now(UTC) - timedelta(days=15)
    original = service.persist_job_artifact(
        tenant, project, job, "mask", PNG, "image/png", "INTERNAL"
    )
    tied = sorted((_new_id(), _new_id()))
    oldest = replace(original, artifact_id=_new_id(), created_at=cutoff - timedelta(days=2))
    older, later = (
        replace(original, artifact_id=artifact_id, created_at=cutoff - timedelta(days=1))
        for artifact_id in tied
    )
    boundary = replace(original, artifact_id=_new_id(), created_at=cutoff)
    other = replace(oldest, artifact_id=_new_id(), tenant_id=foreign)
    for row in (later, boundary, other, older, oldest):
        repository.insert(row)
    assert repository.list_created_before(tenant, cutoff, 2) == [oldest, older]
    assert repository.list_created_before(tenant, cutoff, 5) == [oldest, older, later]
    assert repository.list_created_before(foreign, cutoff, 5) == [other]
