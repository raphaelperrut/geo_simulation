"""GEO-0901 preview worker with a real PostgreSQL registry and Redis broker in CI."""

from collections.abc import Iterator
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID

import pytest
from celery import Celery

from apps.api.routes.geo_0901_configurar_redis_worker import _status
from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import JobRecord, JobService, new_uuid7
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    DatabaseError,
    TransactionManager,
)
from tests.geo.test_geo_0901_handler_previa import (
    EXPECTED,
    GOOGLE_POLICY,
    PRIVATE,
    payload,
    populate_cache,
    settings,
)
from tests.integration.jobs.test_redis_worker import redis_url as redis_url
from tests.integration.jobs.test_redis_worker import transactions as transactions
from workers.main import HANDLERS, build_service, build_worker_app, execute_job
from workers.pipeline.geo_0901_handler_previa import PREPARE_PREVIEW_JOB_TYPE

pytestmark = pytest.mark.integration_database


@dataclass(frozen=True)
class PreviewRun:
    app: Celery
    service: JobService
    jobs: ProcessingJobRepository
    artifacts: JobArtifactRepository
    artifact_root: Path
    tenant: UUID
    project: UUID
    cache_tenant: str


@pytest.fixture
def preview(
    redis_url: str,
    transactions: TransactionManager,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[PreviewRun]:
    cache_tenant, project = f"tenant-{new_uuid7()}", new_uuid7()
    tenant = derive_uuid7("tenant", cache_tenant)
    cache_root, artifact_root = tmp_path / "cache", tmp_path / "artifacts"
    cache_root.mkdir()
    populate_cache(cache_root, cache_tenant, project)

    for name, value in settings(cache_root, artifact_root, GOOGLE_POLICY, owner=True).items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("GEO_REDIS_URL", redis_url)
    # build_worker_app registers the runtime handler. Restore the previous registry for other tests.
    monkeypatch.delitem(HANDLERS, PREPARE_PREVIEW_JOB_TYPE, raising=False)
    app = build_worker_app()
    try:
        app.conf.broker_transport_options = {
            **app.conf.broker_transport_options,
            "global_keyprefix": f"preview-{tenant}:",
        }
        yield PreviewRun(
            app,
            build_service(app),
            ProcessingJobRepository(transactions),
            JobArtifactRepository(transactions),
            artifact_root,
            tenant,
            project,
            cache_tenant,
        )
    finally:
        HANDLERS.pop(PREPARE_PREVIEW_JOB_TYPE, None)
        app.close()


def create_job(run: PreviewRun, **extra: object) -> JobRecord:
    return run.service.create_job(
        tenant_id=run.tenant,
        organization_id=new_uuid7(),
        project_id=run.project,
        job_type=PREPARE_PREVIEW_JOB_TYPE,
        queue="cpu",
        payload=payload(run.cache_tenant, run.project) | extra,
        idempotency_key=str(new_uuid7()),
    )


def assert_artifacts(run: PreviewRun, job_id: UUID, roles: set[str]) -> None:
    rows = run.artifacts.list_by_job(run.tenant, job_id)
    assert len(rows) == len(roles) and {row.role for row in rows} == roles
    assert run.artifacts.list_by_job(new_uuid7(), job_id) == []
    files = set()
    for row in rows:
        assert (row.tenant_id, row.project_id, row.job_id, row.classification) == (
            run.tenant,
            run.project,
            job_id,
            "RESTRICTED",
        )
        assert (row.artifact_type, row.media_type) == EXPECTED[row.role]
        path = run.artifact_root / row.storage_uri.split("/", 3)[-1]
        data = path.read_bytes()
        assert (len(data), sha256(data).hexdigest()) == (row.size_bytes, row.sha256)
        files.update({path, path.with_name(f"{path.name}.meta")})
    assert {path for path in run.artifact_root.rglob("*") if path.is_file()} == files


def test_prepare_preview_publishes_from_real_cache(preview: PreviewRun) -> None:
    job = create_job(preview)
    with preview.app.connection_for_read() as connection, connection.SimpleQueue("cpu") as queue:
        message = queue.get(block=True, timeout=5)
        assert message.headers["task"] == "geo.processing.run_job"
        assert message.payload[:2] == [[str(preview.tenant), str(job.job_id)], {}]
        message.ack()

    assert execute_job(preview.service, preview.tenant, job.job_id, "worker-it") == "SUCCEEDED"
    transitions = preview.jobs.list_transitions(preview.tenant, job.job_id)
    assert [row.progress_phase for row in transitions if row.to_state == "RUNNING"] == [
        "PREPARING",
        "EXECUTING",
        "COMPOSITING",
        "PUBLISHING",
    ]
    final = preview.service.get_status(preview.tenant, job.job_id)
    assert final.state == transitions[-1].to_state == "SUCCEEDED"
    assert "payload" not in _status(final).model_dump()
    assert_artifacts(preview, job.job_id, set(EXPECTED))


def test_prepare_preview_cancels_between_writes(preview: PreviewRun) -> None:
    job = create_job(preview)

    def cancel(name: str) -> None:
        if name == "BEFORE_PUBLICATION" and preview.artifacts.list_by_job(
            preview.tenant, job.job_id
        ):
            preview.service.request_cancel(preview.tenant, job.job_id)

    assert (
        execute_job(
            preview.service,
            preview.tenant,
            job.job_id,
            "worker-it",
            step_hook=cancel,
        )
        == "CANCELLED"
    )
    assert preview.service.get_status(preview.tenant, job.job_id).state == "CANCELLED"
    assert_artifacts(preview, job.job_id, {"patch"})


def test_prepare_preview_retries_partial_publication(
    preview: PreviewRun, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = create_job(preview)
    insert = JobArtifactRepository.insert

    def fail_on_mask(repository: JobArtifactRepository, record: JobArtifactRecord) -> None:
        if record.role == "mask":
            raise DatabaseError(PRIVATE)
        insert(repository, record)

    with monkeypatch.context() as patch:
        patch.setattr(JobArtifactRepository, "insert", fail_on_mask)
        assert execute_job(preview.service, preview.tenant, job.job_id, "worker-it") == "FAILED"
    assert (
        preview.service.get_status(preview.tenant, job.job_id).error_code
        == "ARTIFACT_STORAGE_FAILED"
    )
    assert_artifacts(preview, job.job_id, {"patch"})
    (original_patch,) = preview.artifacts.list_by_job(preview.tenant, job.job_id)

    preview.service.retry(preview.tenant, job.job_id)
    assert execute_job(preview.service, preview.tenant, job.job_id, "worker-it") == "SUCCEEDED"
    assert original_patch in preview.artifacts.list_by_job(preview.tenant, job.job_id)
    assert_artifacts(preview, job.job_id, set(EXPECTED))


def test_prepare_preview_rejects_extra_payload_key(preview: PreviewRun) -> None:
    job = create_job(preview, extra=PRIVATE)
    assert execute_job(preview.service, preview.tenant, job.job_id, "worker-it") == "FAILED"
    final = _status(preview.service.get_status(preview.tenant, job.job_id))
    assert final.error_code == "INVALID_JOB"
    assert PRIVATE not in final.model_dump_json()
    assert PRIVATE not in repr(preview.jobs.list_transitions(preview.tenant, job.job_id))
    assert_artifacts(preview, job.job_id, set())
