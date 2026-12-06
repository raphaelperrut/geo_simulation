"""GEO-0901: Redis broker + worker against PostgreSQL (real services; CI only).

Skipped explicitly without GEO_TEST_REDIS_URL / GEO0202_TEST_DATABASE=1.
"""

import json
import os
import time
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from celery import Celery

from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import (
    JobNotFoundError,
    JobRecord,
    JobService,
    RetryNotAllowedError,
    new_uuid7,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup
from workers.main import build_worker_app, execute_job, load_redis_adapter

pytestmark = pytest.mark.integration_database

DEAD_BROKER = "redis://127.0.0.1:1/0"


@pytest.fixture(scope="module")
def redis_url() -> str:
    url = os.getenv("GEO_TEST_REDIS_URL", "")
    if not url:
        pytest.skip("requires a Redis service (GEO_TEST_REDIS_URL)")
    return url


@pytest.fixture(scope="module")
def transactions() -> TransactionManager:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("requires a dedicated local PostGIS scaffold database")
    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


@pytest.fixture
def app(redis_url: str) -> Celery:
    adapter = load_redis_adapter()
    # A unique broker database prefix is not available on Redis; queues are drained per test.
    celery_app: Celery = adapter.build_celery_app(redis_url)
    return celery_app


def _service(transactions: TransactionManager, app: Celery) -> JobService:
    queue = load_redis_adapter().CeleryJobQueue(app)
    return JobService(ProcessingJobRepository(transactions), queue)


def _create(service: JobService, tenant: UUID, **kwargs: object) -> JobRecord:
    options: dict[str, object] = {
        "tenant_id": tenant,
        "organization_id": new_uuid7(),
        "project_id": None,
        "job_type": "noop_check",
        "queue": "maintenance",
        "payload": {"n": 1},
        "idempotency_key": f"key-{new_uuid7()}",
    }
    options.update(kwargs)
    return service.create_job(**options)  # type: ignore[arg-type]


@pytest.fixture
def tenant() -> Iterator[UUID]:
    yield new_uuid7()


def test_create_execute_succeeded(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    record = _create(service, tenant)
    assert service.get_status(tenant, record.job_id).state == "QUEUED"
    assert execute_job(service, tenant, record.job_id, "worker-it") == "SUCCEEDED"
    final = service.get_status(tenant, record.job_id)
    assert (final.state, final.attempts, final.completion_disposition) == ("SUCCEEDED", 1, "NORMAL")


def test_cancel_before_and_during_execution(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    before = _create(service, tenant)
    assert service.request_cancel(tenant, before.job_id).state == "CANCELLED"
    assert execute_job(service, tenant, before.job_id, "worker-it") == "SKIPPED"

    during = _create(service, tenant)

    def hook(checkpoint: str) -> None:
        if checkpoint == "BEFORE_MODEL_LOAD":
            service.request_cancel(tenant, during.job_id)

    assert execute_job(service, tenant, during.job_id, "worker-it", step_hook=hook) == "CANCELLED"
    assert service.get_status(tenant, during.job_id).state == "CANCELLED"


def test_retry_after_failure_until_max_attempts(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    record = _create(service, tenant, job_type="unknown_type", max_attempts=2)
    assert execute_job(service, tenant, record.job_id, "worker-it") == "FAILED"
    assert service.retry(tenant, record.job_id).state == "QUEUED"
    assert execute_job(service, tenant, record.job_id, "worker-it") == "FAILED"
    with pytest.raises(RetryNotAllowedError):
        service.retry(tenant, record.job_id)
    assert service.get_status(tenant, record.job_id).attempts == 2


def test_expired_lease_times_out(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    record = _create(service, tenant, timeout_seconds=1)
    started = datetime.now(UTC)
    assert service.start(tenant, record.job_id, "worker-it", started) is not None
    swept = service.expire_leases(started + timedelta(seconds=2))
    assert record.job_id in {r.job_id for r in swept}
    assert service.get_status(tenant, record.job_id).state == "TIMED_OUT"


def test_sweep_recovers_stalled_pending_and_times_out_expired_lease(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    from dataclasses import replace

    repository = ProcessingJobRepository(transactions)
    service = JobService(repository, load_redis_adapter().CeleryJobQueue(app))
    stalled = _create(service, tenant)
    job = replace(stalled.job, state="PENDING", version=stalled.version + 1)
    pending = replace(stalled, job=job)
    repository.save(pending, stalled.version)
    leased = _create(service, tenant, timeout_seconds=1)
    started = datetime.now(UTC)
    assert service.start(tenant, leased.job_id, "worker-it", started) is not None
    later = started + timedelta(seconds=120)
    summary = service.recover_stalled(later)
    assert summary.recovered >= 1 and summary.expired >= 1
    assert service.get_status(tenant, stalled.job_id).state == "QUEUED"
    assert service.get_status(tenant, leased.job_id).state == "TIMED_OUT"
    assert execute_job(service, tenant, stalled.job_id, "worker-it") == "SUCCEEDED"


def test_unavailable_redis_keeps_postgres_state(
    transactions: TransactionManager, tenant: UUID
) -> None:
    dead = load_redis_adapter().build_celery_app(DEAD_BROKER)
    service = _service(transactions, dead)
    record = _create(service, tenant)
    assert service.get_status(tenant, record.job_id).state == "QUEUED"
    assert service.request_cancel(tenant, record.job_id).state == "CANCELLED"


def test_tenant_isolation_and_idempotency(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    record = _create(service, tenant, idempotency_key="shared-key-1")
    other = new_uuid7()
    with pytest.raises(JobNotFoundError):
        service.get_status(other, record.job_id)
    assert _create(service, tenant, idempotency_key="shared-key-1").job_id == record.job_id
    assert _create(service, other, idempotency_key="shared-key-1").job_id != record.job_id


def test_payload_round_trip_and_idempotent_replay(
    transactions: TransactionManager, app: Celery, tenant: UUID
) -> None:
    service = _service(transactions, app)
    options = {"organization_id": new_uuid7(), "idempotency_key": "payload-round-trip"}
    original = {"nested": {"tags": ["café", None]}, "n": 1}
    record = _create(service, tenant, payload=original, **options)
    assert service.get_status(tenant, record.job_id).payload == original
    replay = _create(service, tenant, payload={"n": 1, "nested": original["nested"]}, **options)
    assert (replay.job_id, replay.version, replay.payload) == (
        record.job_id,
        record.version,
        original,
    )


@pytest.mark.parametrize(
    "payload", [{"note": "x" * 16_384}, ["not an object"]], ids=["oversized", "array"]
)
def test_postgres_rejects_invalid_job_payload(
    transactions: TransactionManager, app: Celery, tenant: UUID, payload: object
) -> None:
    from psycopg.errors import CheckViolation

    record = _create(_service(transactions, app), tenant)
    with transactions.transaction("local") as connection:
        with pytest.raises(CheckViolation) as rejected, connection.transaction():
            connection.execute(
                "UPDATE processing_job SET payload = %s::jsonb "
                "WHERE tenant_id = %s AND job_id = %s",
                (json.dumps(payload), tenant, record.job_id),
            )
        assert rejected.value.diag.constraint_name == "processing_job_payload_check"


def test_celery_worker_consumes_message_from_redis(
    transactions: TransactionManager, redis_url: str, tenant: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    from celery.contrib.testing.worker import start_worker

    monkeypatch.setenv("GEO_REDIS_URL", redis_url)
    worker_app = build_worker_app()
    service = _service(transactions, worker_app)
    with start_worker(
        worker_app, perform_ping_check=False, pool="solo", queues=["maintenance"], loglevel="INFO"
    ):
        record = _create(service, tenant)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if service.get_status(tenant, record.job_id).state == "SUCCEEDED":
                break
            time.sleep(0.2)
    assert service.get_status(tenant, record.job_id).state == "SUCCEEDED"
