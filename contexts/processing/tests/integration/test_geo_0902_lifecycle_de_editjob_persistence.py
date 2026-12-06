"""GEO-0902 transition history through the runtime PostgreSQL role."""

import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import (
    JobRecord,
    JobService,
    JobVersionConflictError,
    new_uuid7,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    DatabaseError,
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

T0 = datetime(2026, 1, 1, tzinfo=UTC)


class Queue:
    """Transport double; the persistence tests use the actual PostgreSQL repository."""

    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None:
        pass

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None:
        pass


@pytest.fixture
def repository() -> ProcessingJobRepository:
    bootstrap()
    return ProcessingJobRepository(TransactionManager(ConnectionFactory(TenantResolver())))


def _create(service: JobService, tenant_id: UUID | None = None) -> JobRecord:
    return service.create_job(
        tenant_id=tenant_id or new_uuid7(),
        organization_id=new_uuid7(),
        project_id=None,
        job_type="noop_check",
        queue="maintenance",
        payload={},
        idempotency_key="lifecycle-0902",
        now=T0,
        timeout_seconds=1,
    )


def test_successful_lifecycle_is_committed(repository: ProcessingJobRepository) -> None:
    service = JobService(repository, Queue())
    queued = _create(service)
    tenant, job = queued.tenant_id, queued.job_id
    running = service.start(tenant, job, "worker", T0)
    assert running is not None
    done = service.finish_success(tenant, job, T0)
    assert repository.get(tenant, job) == done
    history = repository.list_transitions(tenant, job)
    assert [(row.from_state, row.to_state, row.progress_phase, row.version) for row in history] == [
        ("PENDING", "QUEUED", None, queued.version),
        ("QUEUED", "RUNNING", "PREPARING", running.version),
        ("RUNNING", "SUCCEEDED", None, done.version),
    ]
    assert [row.reason for row in history] == [
        "persisted; handed to the queue",
        "worker lease acquired",
        "worker finished",
    ]
    assert all((row.tenant_id, row.job_id, row.at) == (tenant, job, T0) for row in history)
    assert len({row.transition_id for row in history}) == 3


def test_stale_version_does_not_append(repository: ProcessingJobRepository) -> None:
    service = JobService(repository, Queue())
    queued = _create(service)
    tenant, job = queued.tenant_id, queued.job_id
    running = service.start(tenant, job, "worker", T0)
    assert running is not None
    stale = replace(queued, job=replace(queued.job, state="FAILED", version=running.version))
    before = repository.list_transitions(tenant, job)
    with pytest.raises(JobVersionConflictError):
        repository.save_transition(stale, queued.version, "QUEUED", "stale writer")
    assert repository.get(tenant, job) == running
    assert repository.list_transitions(tenant, job) == before


def test_append_failure_rolls_back_update(repository: ProcessingJobRepository) -> None:
    queued = _create(JobService(repository, Queue()))
    tenant, job = queued.tenant_id, queued.job_id
    before = repository.list_transitions(tenant, job)
    failed = replace(queued, job=queued.job.transition("FAILED", T0))
    with pytest.raises(DatabaseError):
        repository.save_transition(failed, queued.version, "QUEUED", "")
    assert repository.get(tenant, job) == queued
    assert repository.list_transitions(tenant, job) == before


@pytest.mark.parametrize("terminal", ["FAILED", "TIMED_OUT"])
def test_retry_is_committed(repository: ProcessingJobRepository, terminal: str) -> None:
    service = JobService(repository, Queue())
    queued = _create(service)
    tenant, job = queued.tenant_id, queued.job_id
    assert service.start(tenant, job, "worker", T0) is not None
    now = T0 + timedelta(seconds=1)
    if terminal == "FAILED":
        service.finish_failure(tenant, job, "FAILED_FOR_TEST", now)
    else:
        service.expire_leases(now)

    retried = service.retry(tenant, job, now)
    assert repository.get(tenant, job) == retried
    transition = repository.list_transitions(tenant, job)[-1]
    assert (transition.from_state, transition.to_state, transition.reason) == (
        terminal,
        "QUEUED",
        "retry",
    )
    assert (transition.version, transition.at, transition.progress_phase) == (
        retried.version,
        now,
        None,
    )


def test_history_is_tenant_scoped(repository: ProcessingJobRepository) -> None:
    service = JobService(repository, Queue())
    first, second = _create(service), _create(service)
    assert repository.list_transitions(first.tenant_id, first.job_id)
    assert repository.list_transitions(second.tenant_id, second.job_id)
    assert repository.list_transitions(first.tenant_id, second.job_id) == []
    assert repository.list_transitions(second.tenant_id, first.job_id) == []
