"""Quick Edit HTTP contract, shared session persistence, and worker refusal."""

import json
import multiprocessing
import os
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock, patch
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api import geo_1203_quick_edit_wiring as wiring
from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.geo_1203_license_gate import LicenseHashMismatchError
from apps.api.main import app
from apps.api.routes import geo_1203_quick_edit as routes
from apps.api.routes.geo_0901_configurar_redis_worker import get_project_gate
from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import QwenImageEditBackend
from contexts.ai.adapters.persistence.geo_1004_router_audit import RouterAuditRepository
from contexts.editing.adapters.persistence.geo_1203_quick_edit_sessions import (
    LocalQuickEditSessionStore,
)
from contexts.editing.application.geo_1203_quick_edit import (
    BaseImage,
    InvalidSessionStateError,
    LicenseDecision,
    LicenseDeniedError,
    PendingQuickEdit,
    SessionNotFoundError,
    UserMaskInput,
    VariationIndexOutOfRangeError,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from workers.main import JobContext, JobFailure, build_quick_edit_handler

pytestmark = pytest.mark.contract_api
PROJECT = uuid4()
BODY = {
    "instruction": "pavimentar o quintal",
    "source_id": "source-0001",
    "base_id": "base-0001",
    "mask_id": "mask-0001",
}
PATH = f"/v1/projects/{PROJECT}/quick-edits"
ACCEPT_PATH = f"/v1/projects/{PROJECT}/sources/source-0001/license-acceptance"


class Inputs:
    def __init__(self, found: bool = True) -> None:
        self.found = found
        self.calls: list[tuple[str, str, str, str, str]] = []

    def load(
        self, tenant: str, project: str, source_id: str, base_id: str, mask_id: str
    ) -> tuple[BaseImage, UserMaskInput] | None:
        self.calls.append((tenant, project, source_id, base_id, mask_id))
        if not self.found:
            return None
        return (
            BaseImage(
                base_id, tenant, project, 1, 1, b"\xff\0\0", "EPSG:31983", (1, 0, 0, 0, -1, 0)
            ),
            UserMaskInput(mask_id, tenant, base_id, 1, 1, b"\1"),
        )


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.delenv("GEO_JOB_ARTIFACT_ROOT", raising=False)
    monkeypatch.setenv("GEO_REDIS_URL", "redis://unused")
    monkeypatch.setattr(app.state, "dev_local_auth", True, raising=False)
    monkeypatch.setitem(app.dependency_overrides, get_project_gate, lambda: lambda *_: True)
    with TestClient(app, client=("127.0.0.1", 50000)) as test_client:
        yield test_client
    for name in ("quick_edit_service", "quick_edit_inputs", "quick_edit_license"):
        delattr(app.state, name)


def test_unconfigured_is_fail_closed(client: TestClient) -> None:
    response = client.post(PATH, json=BODY)
    assert response.status_code == 501 and response.json()["code"] == "QUICK_EDIT_NOT_CONFIGURED"


def test_configured_lifespan_wires_service_and_inputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", str(tmp_path))
    with TestClient(app):
        assert isinstance(app.state.quick_edit_inputs, wiring.ArtifactQuickEditInputs)
        assert app.state.quick_edit_service is not None


def _worker_refusal(root: Path, job_id: UUID, kwargs: dict[str, Any]) -> None:
    runtime = wiring.build_quick_edit_runtime({"GEO_JOB_ARTIFACT_ROOT": str(root)})
    assert runtime is not None
    audit = Mock()
    phases: list[str] = []
    with (
        patch.object(
            wiring.CatalogQuickEditLicense, "authorize", return_value=LicenseDecision(True, "v2")
        ),
        patch.object(RouterAuditRepository, "append", side_effect=audit),
        pytest.raises(JobFailure, match="EDIT_REFUSED"),
    ):
        build_quick_edit_handler(runtime.service)(
            JobContext(
                kwargs["tenant_id"],
                job_id,
                kwargs["payload"],
                f"worker:{os.getpid()}",
                kwargs["organization_id"],
                kwargs["project_id"],
                phases.append,
            ),
            lambda _: None,
        )
    record = audit.call_args.args[0]
    (root / "worker-refusal.json").write_text(
        json.dumps(
            {
                "pid": os.getpid(),
                "phases": phases,
                "outcome": record.outcome,
                "audit_id": str(record.id),
                "candidate_codes": [
                    code
                    for candidate in record.rejected_candidates
                    for code in candidate.reason_codes
                ],
            }
        )
    )


@pytest.mark.parametrize("tenant", ["local", "dev-local"])
def test_submit_queues_before_worker_refusal(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    tenant: str,
) -> None:
    # Exercise the production registry, storage and router, substituting only the database ports.
    monkeypatch.setattr(
        wiring.CatalogQuickEditLicense, "authorize", lambda *_: LicenseDecision(True, "v2")
    )
    audit = Mock()
    monkeypatch.setattr(RouterAuditRepository, "append", lambda _, record: audit(record))
    inputs = Inputs()
    api = wiring.build_quick_edit_runtime({"GEO_JOB_ARTIFACT_ROOT": str(tmp_path)})
    assert api is not None
    inference = Mock(side_effect=AssertionError("inference attempted in the API"))
    monkeypatch.setattr(QwenImageEditBackend, "execute", inference)
    app.state.quick_edit_inputs, app.state.quick_edit_service = inputs, api.service
    owner = Principal("principal-owner", "organization-1")
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: owner)
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: tenant)
    job_id = uuid4()
    jobs = Mock()
    snapshots = LocalQuickEditSessionStore(tmp_path)

    def enqueue(**kwargs: Any) -> Any:
        session_id = kwargs["payload"]["session_id"]
        assert UUID(session_id)
        assert isinstance(snapshots.get(tenant, owner.principal_id, session_id), PendingQuickEdit)
        audit.assert_not_called()
        return SimpleNamespace(job_id=job_id)

    jobs.create_job.side_effect = enqueue
    monkeypatch.setattr(routes, "get_job_service", lambda: jobs)
    response = client.post(PATH, json=BODY)
    assert response.status_code == 202
    assert response.json()["job_id"] == str(job_id)
    session_id = response.json()["session_id"]
    kwargs = jobs.create_job.call_args.kwargs
    assert kwargs["tenant_id"] == derive_uuid7("tenant", tenant)
    assert kwargs["job_type"] == "quick_edit" and kwargs["queue"] == "gpu"
    assert inputs.calls[0][:3] == (tenant, str(PROJECT), BODY["source_id"])
    audit.assert_not_called()

    inference.assert_not_called()
    worker = multiprocessing.get_context("spawn").Process(
        target=_worker_refusal, args=(tmp_path, job_id, kwargs)
    )
    worker.start()
    worker.join(timeout=20)
    if worker.is_alive():
        worker.terminate()
        worker.join()
    assert worker.exitcode == 0
    result = json.loads((tmp_path / "worker-refusal.json").read_text())
    assert result["pid"] == worker.pid != os.getpid()
    assert result["phases"] == ["EXECUTING", "PUBLISHING"]
    assert result["outcome"] == "REFUSED"
    assert "MANIFEST_EXECUTION_INELIGIBLE" in result["candidate_codes"]
    choice = client.post(f"/v1/quick-edits/{session_id}/choice", json={"index": 0})
    assert choice.status_code == 422
    assert choice.json()["reason_codes"] == ["NO_ELIGIBLE_CANDIDATE"]
    assert choice.json()["audit_id"] == result["audit_id"]

    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: Principal("other", tenant))
    assert client.post(f"/v1/quick-edits/{session_id}/choice", json={"index": 0}).status_code == 404
    assert client.post(f"/v1/quick-edits/{session_id}/rollback").status_code == 404


def test_submit_never_runs_inference_inline(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    api = wiring.build_quick_edit_runtime({"GEO_JOB_ARTIFACT_ROOT": str(tmp_path)})
    assert api is not None
    forbidden = Mock(side_effect=AssertionError("execution inside the API process"))
    for target in (QwenImageEditBackend, type(api.service)):
        for name in ("execute", "run_prepared", "submit", "_execute"):
            if hasattr(target, name):
                monkeypatch.setattr(target, name, forbidden)
    monkeypatch.setattr(
        wiring.CatalogQuickEditLicense, "authorize", lambda *_: LicenseDecision(True, "v2")
    )
    app.state.quick_edit_inputs, app.state.quick_edit_service = Inputs(), api.service
    owner = Principal("principal-owner", "organization-1")
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: owner)
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "local")
    jobs = Mock()
    jobs.create_job.return_value = SimpleNamespace(job_id=uuid4())
    monkeypatch.setattr(routes, "get_job_service", lambda: jobs)
    api_pid = os.getpid()
    response = client.post(PATH, json=BODY)
    assert response.status_code == 202
    assert os.getpid() == api_pid
    forbidden.assert_not_called()
    jobs.create_job.assert_called_once()
    assert not (tmp_path / "worker-refusal.json").exists()


def test_license_denied_and_missing_inputs(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = Mock()
    service.prepare.side_effect = LicenseDeniedError("no attestation")
    monkeypatch.setattr(routes, "get_job_service", Mock())
    app.state.quick_edit_inputs, app.state.quick_edit_service = Inputs(), service
    assert client.post(PATH, json=BODY).status_code == 403
    app.state.quick_edit_inputs = Inputs(found=False)
    assert client.post(PATH, json=BODY).status_code == 404


def test_server_fields_are_rejected(client: TestClient) -> None:
    for extra in ({"tenant_id": "local"}, {"seed": 1}, {"model_manifest_id": "no-model-user-mask"}):
        assert client.post(PATH, json=BODY | extra).status_code == 422
    assert client.post(PATH, json=BODY | {"variations": 4}).status_code == 422


def test_choice_rollback_and_acceptance_require_identity() -> None:
    with TestClient(app, client=("198.51.100.1", 50000)) as client:
        assert (
            client.post("/v1/quick-edits/session-0001/choice", json={"index": 0}).status_code == 401
        )
        assert client.post("/v1/quick-edits/session-0001/rollback").status_code == 401
        assert client.post(ACCEPT_PATH, json={"license_text_hash": "a" * 64}).status_code == 401


def test_acceptance_rejects_invalid_hash_and_maps_conflict(client: TestClient) -> None:
    license_service = Mock()
    app.state.quick_edit_license = license_service
    assert client.post(ACCEPT_PATH, json={"license_text_hash": "A" * 64}).status_code == 422
    license_service.accept.assert_not_called()
    license_service.accept.side_effect = LicenseHashMismatchError("stale terms")
    assert client.post(ACCEPT_PATH, json={"license_text_hash": "a" * 64}).status_code == 409
    attestation = uuid4()
    license_service.accept.side_effect = None
    license_service.accept.return_value = attestation
    accepted = client.post(ACCEPT_PATH, json={"license_text_hash": "b" * 64})
    assert accepted.status_code == 201 and accepted.json()["attestation_id"] == str(attestation)
    license_service.accept.assert_called_with(
        "dev-local", "dev-local", "dev-local", str(PROJECT), "source-0001", "b" * 64
    )


TERMS_PATH = f"/v1/projects/{PROJECT}/sources/source-0001/license-terms"


def test_license_terms_read_is_authenticated_scoped_and_read_only(client: TestClient) -> None:
    app.state.quick_edit_license = None
    assert client.get(TERMS_PATH).status_code == 501
    license_service = Mock()
    app.state.quick_edit_license = license_service
    license_service.terms.return_value = None
    assert client.get(TERMS_PATH).status_code == 404
    license_service.terms.return_value = ("texto", "c" * 64)
    ok = client.get(TERMS_PATH)
    assert ok.status_code == 200
    assert ok.json() == {"license_text": "texto", "license_text_hash": "c" * 64}
    license_service.terms.assert_called_with("dev-local", "dev-local", "source-0001")
    with TestClient(app, client=("198.51.100.1", 50000)) as anonymous:
        assert anonymous.get(TERMS_PATH).status_code == 401


IMAGE_PATH = "/v1/quick-edits/session-0001/variations/0/image"


def test_variation_image_unconfigured_is_fail_closed(client: TestClient) -> None:
    response = client.get(IMAGE_PATH)
    assert response.status_code == 501 and response.json()["code"] == "QUICK_EDIT_NOT_CONFIGURED"


def test_variation_image_returns_metadata_free_png_with_no_store(client: TestClient) -> None:
    service = Mock()
    service.variation_image.return_value = (b"\xff\0\0\0\xff\0", 2, 1)
    app.state.quick_edit_service = service
    response = client.get(IMAGE_PATH)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.headers["cache-control"] == "private, no-store"
    assert response.headers["pragma"] == "no-cache" and response.headers["expires"] == "0"
    assert "etag" not in response.headers and "last-modified" not in response.headers
    assert response.content.startswith(b"\x89PNG\r\n\x1a\n")
    assert b"tEXt" not in response.content and b"eXIf" not in response.content
    service.variation_image.assert_called_once_with("session-0001", "dev-local", "dev-local", 0)


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (SessionNotFoundError("x"), 404),
        (InvalidSessionStateError("x"), 409),
        (VariationIndexOutOfRangeError("x"), 422),
    ],
)
def test_variation_image_maps_errors(client: TestClient, error: Exception, status: int) -> None:
    service = Mock()
    service.variation_image.side_effect = error
    app.state.quick_edit_service = service
    assert client.get(IMAGE_PATH).status_code == status


@pytest.mark.parametrize("index", ["-1", "abc", "1.5"])
def test_variation_image_rejects_invalid_index(client: TestClient, index: str) -> None:
    service = Mock()
    app.state.quick_edit_service = service
    response = client.get(f"/v1/quick-edits/session-0001/variations/{index}/image")
    assert response.status_code == 422
    service.variation_image.assert_not_called()


def test_base_id_accepts_xyz_layer_but_loader_decides(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(routes, "get_job_service", Mock())
    app.state.quick_edit_inputs, app.state.quick_edit_service = Inputs(found=False), Mock()
    assert client.post(PATH, json=BODY | {"base_id": "geo-xyz"}).status_code == 404


@pytest.mark.parametrize("bad", ["foo/bar", "http://x", "foo*bar", "geo-xy"])
def test_base_id_rejects_invalid_ids(client: TestClient, bad: str) -> None:
    app.state.quick_edit_inputs, app.state.quick_edit_service = Inputs(), Mock()
    assert client.post(PATH, json=BODY | {"base_id": bad}).status_code == 422


def test_openapi_publishes_the_quick_edit_routes() -> None:
    document = app.openapi()
    assert document == json.loads(Path("openapi.json").read_text(encoding="utf-8"))
    assert "202" in document["paths"]["/v1/projects/{project_id}/quick-edits"]["post"]["responses"]
    assert "/v1/quick-edits/{session_id}/choice" in document["paths"]
    assert "/v1/quick-edits/{session_id}/rollback" in document["paths"]
    assert "get" in document["paths"]["/v1/quick-edits/{session_id}/variations/{index}/image"]
    assert "/v1/projects/{project_id}/sources/{source_id}/license-acceptance" in document["paths"]
