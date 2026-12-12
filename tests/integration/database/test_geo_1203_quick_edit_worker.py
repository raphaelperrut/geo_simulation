"""Quick Edit cross-process integration against the isolated PostGIS scaffold."""

import json
import multiprocessing
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import Mock
from uuid import UUID, uuid4

import numpy as np
import pytest
from fastapi.testclient import TestClient
from rasterio.io import MemoryFile  # type: ignore[import-untyped]
from rasterio.transform import from_origin  # type: ignore[import-untyped]

from apps.api.dependencies import Principal, get_principal, get_tenant, new_uuid7
from apps.api.geo_1203_quick_edit_wiring import ArtifactQuickEditInputs
from apps.api.main import app
from apps.api.routes import geo_1203_quick_edit as quick_edit
from apps.api.routes.geo_0904_progresso_em_tempo_real import _event
from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import QwenImageEditBackend
from contexts.ai.adapters.persistence.geo_1004_router_audit import RouterAuditRepository
from contexts.ai.application.geo_1203_quick_edit import schema_tenant_id
from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.adapters.persistence.source_terms_repository import SourceTermsRepository
from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    Scope,
    SourceKind,
)
from contexts.catalog.domain.source_terms import SourceTerms
from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import JobRecord, JobService
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.processing.domain.job import JobState
from contexts.projects.adapters.persistence.project_repository import ProjectRepository
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope as ProjectScope
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactService
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap.geo_0202_configurar_postgresql_postgis import bootstrap
from workers.main import build_worker_app, execute_job

pytestmark = pytest.mark.integration_database
IMAGE_LIMITS = StorageLimits(
    default_max_bytes=1 << 20, allowed_media_types=frozenset({"image/png", "image/tiff"})
)


def _transactions() -> TransactionManager:
    return TransactionManager(ConnectionFactory(TenantResolver()))


def _trace(path: Path, record: JobRecord) -> None:
    data = next(line[6:] for line in _event(record, []).splitlines() if line.startswith("data: "))
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"pid": os.getpid(), **json.loads(data)}) + "\n")


def _work(tenant_id: UUID, job_id: UUID, trace: Path) -> None:
    class TracedRepository(ProcessingJobRepository):
        def save_transition(
            self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
        ) -> None:
            super().save_transition(record, expected_version, from_state, reason)
            _trace(trace, record)

    build_worker_app()
    service = JobService(TracedRepository(_transactions()), Mock())
    assert execute_job(service, tenant_id, job_id, f"worker:{os.getpid()}") == "FAILED"


def _image(driver: str, pixels: np.ndarray[Any, Any]) -> bytes:
    bands, height, width = pixels.shape
    options = (
        {"crs": "EPSG:3857", "transform": from_origin(1, 2, 1, 1), "photometric": "RGB"}
        if driver == "GTiff"
        else {}
    )
    with MemoryFile() as file:
        with file.open(
            driver=driver, width=width, height=height, count=bands, dtype="uint8", **options
        ) as dataset:
            dataset.write(pixels)
        return bytes(file.read())


def test_loader_verifies_scope_and_decodes_existing_preview_artifacts(tmp_path: Path) -> None:
    tenant_name = "dev-local"
    tenant, project, job = derive_uuid7("tenant", tenant_name), uuid4(), uuid4()
    repository, jobs = Mock(), Mock()
    disk = LocalDiskObjectStore(tmp_path, IMAGE_LIMITS)
    writer = JobArtifactService(disk, repository)
    base = writer.persist_job_artifact(
        tenant,
        project,
        job,
        "patch",
        _image("GTiff", np.full((3, 2, 2), 255, dtype=np.uint8)),
        "image/tiff",
        "RESTRICTED",
    )
    mask = writer.persist_job_artifact(
        tenant,
        project,
        job,
        "mask",
        _image("PNG", np.array([[[255, 0], [0, 255]]], dtype=np.uint8)),
        "image/png",
        "RESTRICTED",
    )
    repository.find_project_artifacts.side_effect = lambda t, p, _: (
        [base, mask] if (t, p) == (tenant, project) else []
    )
    jobs.get.return_value.state = "SUCCEEDED"
    jobs.get.return_value.job_type = "prepare_preview"
    jobs.get.return_value.job.project_id = derive_uuid7("project", str(project))
    jobs.get.return_value.payload = {"source_id": "source"}
    loader = ArtifactQuickEditInputs(repository, jobs, disk, 7)

    base_id, mask_id = str(base.artifact_id), str(mask.artifact_id)
    assert loader.load("local", str(project), "source", base_id, mask_id) is None
    assert loader.load(tenant_name, str(uuid4()), "source", base_id, mask_id) is None
    jobs.get.assert_not_called()
    assert loader.load(tenant_name, str(project), "other-source", base_id, mask_id) is None
    loaded = loader.load(tenant_name, str(project), "source", base_id, mask_id)
    assert loaded is not None
    patch, selection = loaded
    assert patch.data == b"\xff" * 12 and patch.crs == "EPSG:3857"
    assert patch.transform == (1, 0, 1, 0, -1, 2)
    assert selection.base_id == patch.base_id and selection.data == b"\1\0\0\1"


@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1",
    reason="requires a dedicated local PostGIS scaffold database",
)
@pytest.mark.parametrize("tenant", ["local", "dev-local"])
def test_job_uses_postgres_and_shared_session_across_processes(
    tenant: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    bootstrap()
    transactions = _transactions()
    owner = Principal(f"owner-{uuid4().hex}", f"org-{uuid4().hex}")
    tenant_id = derive_uuid7("tenant", tenant)
    organization_id = derive_uuid7("organization", owner.organization_id)
    source_id = f"src_{uuid4().hex}"
    project_id = str(uuid4())
    other_project_id = str(uuid4())
    # The acceptance attestation FK-references source_terms(tenant, "<policy>.terms", 1, hash).
    terms = SourceTerms.create(
        "provider-policy.google-satellite.terms", 1, "licence text", datetime.now(UTC)
    )
    license_hash = str(terms.license_text_hash)
    with transactions.transaction(tenant) as connection:
        SourceTermsRepository(connection, tenant_id=tenant).save(terms)
        projects = ProjectRepository(connection)
        for identifier in (project_id, other_project_id):
            projects.create(ProjectScope(tenant, owner.organization_id, identifier), "Test")
        sources = DataSourceRepository(connection)
        sources.save(
            DataSource(
                Scope(tenant, owner.organization_id),
                source_id,
                owner.principal_id,
                SourceKind.WMS,
                "https://maps.example.test/wms",
                "provider-policy.google-satellite",
                GeoSpec(
                    4326, Affine(1, 0, 0, 0, -1, 1), Bounds(0, 0, 1, 1), NoData(NoDataMode.ALPHA)
                ),
                new_uuid7(),
                "google-satellite",
                license_hash,
            )
        )
        sources.flush()

    queue = Mock()
    jobs = JobService(ProcessingJobRepository(transactions), queue)
    producer = jobs.create_job(
        tenant_id=tenant_id,
        organization_id=organization_id,
        project_id=derive_uuid7("project", project_id),
        job_type="prepare_preview",
        queue="cpu",
        payload={"source_id": source_id},
        idempotency_key=f"preview:{uuid4()}",
    )
    jobs.start(tenant_id, producer.job_id, "fixture")
    jobs.finish_success(tenant_id, producer.job_id)
    artifacts = JobArtifactService(
        LocalDiskObjectStore(tmp_path, IMAGE_LIMITS), JobArtifactRepository(transactions)
    )
    patch = _image("GTiff", np.full((3, 2, 2), 255, dtype=np.uint8))
    selection = _image("PNG", np.full((1, 2, 2), 255, dtype=np.uint8))

    def persist(scope: UUID, project: str, role: str, data: bytes, mime: str) -> str:
        return str(
            artifacts.persist_job_artifact(
                scope, UUID(project), producer.job_id, role, data, mime, "RESTRICTED"
            ).artifact_id
        )

    base_id = persist(tenant_id, project_id, "patch", patch, "image/tiff")
    mask_id = persist(tenant_id, project_id, "mask", selection, "image/png")
    foreign_tenant = derive_uuid7("tenant", "dev-local" if tenant == "local" else "local")
    other_tenant_mask = persist(foreign_tenant, project_id, "mask", selection, "image/png")
    other_project_mask = persist(tenant_id, other_project_id, "mask", selection, "image/png")

    monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", str(tmp_path))
    monkeypatch.setenv("GEO_REDIS_URL", "redis://unused")
    monkeypatch.setattr(quick_edit, "get_job_service", lambda: jobs)
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: owner)
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: tenant)
    inference = Mock(side_effect=AssertionError("inference attempted in the API process"))
    monkeypatch.setattr(QwenImageEditBackend, "execute", inference)
    trace = tmp_path / "quick-edit-events.jsonl"
    with TestClient(app) as client:
        path = f"/v1/projects/{project_id}/quick-edits"
        license_path = f"/v1/projects/{project_id}/sources/{source_id}/license-acceptance"
        assert client.post(license_path, json={"license_text_hash": "b" * 64}).status_code == 409
        assert (
            client.post(license_path, json={"license_text_hash": license_hash}).status_code == 201
        )
        body = {
            "instruction": "pavimentar",
            "source_id": source_id,
            "base_id": base_id,
            "mask_id": mask_id,
        }
        misses = [
            client.post(path, json=body | {"mask_id": identifier})
            for identifier in (str(uuid4()), other_tenant_mask, other_project_mask)
        ]
        assert [response.status_code for response in misses] == [404, 404, 404]
        assert all(
            response.json()["code"] == "INPUT_NOT_OWNED"
            and response.json()["detail"] == misses[0].json()["detail"]
            for response in misses
        )
        accepted = client.post(path, json=body)
        assert accepted.status_code == 202, accepted.text
        inference.assert_not_called()

    job_id = UUID(accepted.json()["job_id"])
    queued = jobs.get_status(tenant_id, job_id)
    assert queued.state == "QUEUED"
    queue.enqueue.assert_called_with(tenant_id, job_id, "gpu")
    _trace(trace, queued)
    worker = multiprocessing.get_context("spawn").Process(
        target=_work, args=(tenant_id, job_id, trace)
    )
    worker.start()
    worker.join(timeout=30)
    if worker.is_alive():
        worker.terminate()
        worker.join()
    assert worker.exitcode == 0
    events = [json.loads(line) for line in trace.read_text().splitlines()]
    assert [event["state"] for event in events] == [
        "QUEUED",
        "RUNNING",
        "RUNNING",
        "RUNNING",
        "FAILED",
    ]
    assert [event["progress_phase"] for event in events[1:4]] == [
        "PREPARING",
        "EXECUTING",
        "PUBLISHING",
    ]
    assert {event["job_id"] for event in events} == {str(job_id)}
    assert events[-1]["error_code"] == "EDIT_REFUSED"
    assert events[0]["pid"] == os.getpid()
    assert {event["pid"] for event in events[1:]} == {worker.pid}
    assert worker.pid != os.getpid()

    with TestClient(app) as client:
        session_id = accepted.json()["session_id"]
        refused = client.post(f"/v1/quick-edits/{session_id}/choice", json={"index": 0})
    assert refused.status_code == 422
    assert refused.json()["reason_codes"] == ["NO_ELIGIBLE_CANDIDATE"]
    audits = RouterAuditRepository(
        transactions, tenant_id=schema_tenant_id(tenant), connection_tenant=tenant
    ).list_by_project(project_id)
    assert len(audits) == 1 and str(audits[0].record.id) == refused.json()["audit_id"]
    assert any(
        "MANIFEST_EXECUTION_INELIGIBLE" in candidate.reason_codes
        for candidate in audits[0].record.rejected_candidates
    )
