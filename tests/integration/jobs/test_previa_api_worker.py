"""Create a preview through the API and consume it from Redis with the real worker."""

import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from celery.contrib.testing.worker import start_worker
from fastapi.testclient import TestClient

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes.geo_0901_configurar_redis_worker import get_job_service
from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.projects.adapters.persistence.project_repository import ProjectRepository
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope
from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import TransactionManager
from tests.geo.test_geo_0901_handler_previa import (
    EXPECTED,
    GOOGLE_POLICY,
    payload,
    populate_cache,
    settings,
)
from tests.integration.jobs.test_prepare_preview_worker import (
    PreviewRun,
    assert_artifacts,
)
from tests.integration.jobs.test_redis_worker import redis_url as redis_url
from tests.integration.jobs.test_redis_worker import transactions as transactions
from workers.main import HANDLERS, build_service, build_worker_app, load_redis_adapter
from workers.pipeline.geo_0901_handler_previa import PREPARE_PREVIEW_JOB_TYPE

pytestmark = pytest.mark.integration_database


@dataclass
class PreviewApi:
    run: PreviewRun
    client: TestClient
    tenant: str
    body: dict[str, Any]

    @property
    def path(self) -> str:
        return f"/projects/{self.run.project}"

    def create(self) -> UUID:
        response = self.client.post(f"{self.path}/previews", json=self.body)
        assert response.status_code == 202, response.text
        assert set(response.json()) == {"job_id", "state", "progress_phase"}
        return UUID(response.json()["job_id"])

    def wait_for_job(self, job: UUID, expected: str) -> dict[str, Any]:
        queues = load_redis_adapter().load_worker_config()["queues"]
        assert "cpu" in queues
        with start_worker(self.run.app, perform_ping_check=False, pool="solo", queues=queues):
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                response = self.client.get(f"{self.path}/jobs/{job}")
                assert response.status_code == 200
                status: dict[str, Any] = response.json()
                assert {"payload", "cache_tenant", "edit_plan", "bbox"}.isdisjoint(status)
                if status["state"] in {"SUCCEEDED", "FAILED"}:
                    assert status["state"] == expected, status
                    return status
                time.sleep(0.2)
        pytest.fail(f"worker did not reach {expected}")


@pytest.fixture
def preview_api(
    redis_url: str,
    transactions: TransactionManager,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[PreviewApi]:
    cache_tenant, organization, project = "tenant-a", "org", uuid4()
    tenant_id = derive_uuid7("tenant", cache_tenant)
    with transactions.transaction("local") as connection:
        ProjectRepository(connection).create(
            Scope(cache_tenant, organization, str(project)), "Test"
        )

    cache_root, artifact_root = tmp_path / "cache", tmp_path / "artifacts"
    cache_root.mkdir()
    for tenant in (cache_tenant, "tenant-b"):
        populate_cache(cache_root, tenant, project)
    for name, value in settings(cache_root, artifact_root, GOOGLE_POLICY, owner=True).items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("GEO_REDIS_URL", redis_url)
    monkeypatch.delitem(HANDLERS, PREPARE_PREVIEW_JOB_TYPE, raising=False)
    worker = build_worker_app()
    try:
        worker.conf.broker_transport_options = {
            **worker.conf.broker_transport_options,
            "global_keyprefix": f"preview-api-{project}:",
        }
        run = PreviewRun(
            worker,
            build_service(worker),
            ProcessingJobRepository(transactions),
            JobArtifactRepository(transactions),
            artifact_root,
            tenant_id,
            project,
            cache_tenant,
        )
        body = payload(cache_tenant, project)
        del body["cache_tenant"], body["project_id"]
        api = PreviewApi(run, TestClient(app), cache_tenant, body)
        monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: api.tenant)
        monkeypatch.setitem(
            app.dependency_overrides, get_principal, lambda: Principal("principal", organization)
        )
        monkeypatch.setitem(app.dependency_overrides, get_job_service, lambda: run.service)
        yield api
    finally:
        HANDLERS.pop(PREPARE_PREVIEW_JOB_TYPE, None)
        worker.close()


def test_api_preview_is_consumed_and_publishes_four_artifacts(preview_api: PreviewApi) -> None:
    job = preview_api.create()
    run = preview_api.run
    record = run.service.get_status(run.tenant, job)
    assert record.queue == "cpu"
    assert record.job.project_id == derive_uuid7("project", str(run.project))
    assert record.payload == preview_api.body | {
        "cache_tenant": "tenant-a",
        "project_id": str(run.project),
    }
    assert preview_api.wait_for_job(job, "SUCCEEDED")["error_code"] is None
    assert_artifacts(run, job, set(EXPECTED))


def test_other_tenant_and_missing_project_return_same_problem(preview_api: PreviewApi) -> None:
    preview_api.tenant = "tenant-b"
    existing = preview_api.client.post(f"{preview_api.path}/previews", json=preview_api.body)
    missing = preview_api.client.post(f"/projects/{uuid4()}/previews", json=preview_api.body)
    assert existing.status_code == missing.status_code == 404
    assert existing.headers["content-type"] == missing.headers["content-type"]
    existing_problem, missing_problem = existing.json(), missing.json()
    del existing_problem["correlation_id"], missing_problem["correlation_id"]
    assert existing_problem == missing_problem
    assert str(preview_api.run.project) not in existing.text


def test_tampered_cache_tenant_is_rejected_before_access(
    preview_api: PreviewApi, transactions: TransactionManager, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = preview_api.create()
    with transactions.transaction("local") as connection:
        cursor = connection.execute(
            "UPDATE processing_job SET payload = payload || %s::jsonb "
            "WHERE tenant_id = %s AND job_id = %s",
            ('{"cache_tenant":"tenant-b"}', str(preview_api.run.tenant), str(job)),
        )
        assert cursor.rowcount == 1

    reads: list[str] = []
    get_tile = DiskTileCacheStore.get_tile

    def track_read(store: DiskTileCacheStore, key: str, *, require_integrity: bool) -> bytes | None:
        reads.append(key)
        return get_tile(store, key, require_integrity=require_integrity)

    monkeypatch.setattr(DiskTileCacheStore, "get_tile", track_read)
    assert preview_api.wait_for_job(job, "FAILED")["error_code"] == "INVALID_JOB"
    assert reads == []
    assert_artifacts(preview_api.run, job, set())


def test_generic_jobs_endpoint_cannot_submit_preview(preview_api: PreviewApi) -> None:
    response = preview_api.client.post(
        f"{preview_api.path}/jobs",
        json={
            "job_type": "prepare_preview",
            "payload": payload("tenant-a", preview_api.run.project),
        },
        headers={"Idempotency-Key": "preview-rejected"},
    )
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
