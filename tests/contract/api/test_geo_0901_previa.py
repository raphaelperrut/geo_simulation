"""HTTP contract for creating a preview under an authenticated project."""

import json
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.routes import geo_0901_previa
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from tests.contract.api.test_geo_0901_configurar_redis_worker import (
    KEY,
    OTHER_PROJECT,
    PROJECT,
    Env,
)
from tests.contract.api.test_geo_0901_configurar_redis_worker import client as client
from tests.contract.api.test_geo_0901_configurar_redis_worker import env as env

pytestmark = pytest.mark.contract_api
BODY: dict[str, Any] = {
    "source_id": "source",
    "bbox": [1, 1, 2, 2],
    "zoom": 2,
    "edit_plan": {"steps": [{"operation": "invert"}]},
}
PATH = f"/projects/{PROJECT}/previews"


@pytest.fixture(autouse=True)
def cache_sources(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "GEO_AOI_CACHE_SOURCES",
        '{"source":{"url_template":"https://tiles.invalid/{z}/{x}/{y}.png"}}',
    )


def test_preview_openapi() -> None:
    spec = app.openapi()
    assert spec == json.loads(Path("openapi.json").read_text(encoding="utf-8"))
    schemas = spec["components"]["schemas"]
    request = schemas["CreatePreviewRequest"]
    assert request["additionalProperties"] is False
    assert set(request["required"]) == set(request["properties"]) == set(BODY)
    assert (
        request["properties"]["bbox"]["minItems"] == request["properties"]["bbox"]["maxItems"] == 4
    )
    assert request["properties"]["zoom"]["minimum"] == 0
    assert request["properties"]["zoom"]["maximum"] == 22
    assert schemas["PreviewEditPlan"]["properties"]["steps"]["maxItems"] == 256
    for prefix in ("", "/api/v1", "/v1"):
        route = spec["paths"][f"{prefix}/projects/{{project_id}}/previews"]["post"]
        assert route["requestBody"]["content"]["application/json"]["schema"]["$ref"].endswith(
            "/CreatePreviewRequest"
        )
        assert route["responses"]["202"]["content"]["application/json"]["schema"]["$ref"].endswith(
            "/JobAccepted"
        )
        assert "application/problem+json" in route["responses"]["422"]["content"]
        header = next(param for param in route["parameters"] if param["name"] == "Idempotency-Key")
        assert header["required"] is False


@pytest.mark.parametrize(
    "changes",
    [
        {"bbox": [1, 2, 3]},
        {"bbox": [1, 2, "3", 4]},
        {"bbox": [3, 2, 1, 4]},
        {"bbox": [1, 1, 10**400, 2]},
        {"source_id": "unknown-source"},
        {"zoom": 23},
        {"zoom": True},
        {"edit_plan": {"steps": [{"operation": "invert"}] * 257}},
        {"edit_plan": {"steps": [{"operation": "private-operation"}]}},
        {"edit_plan": {"steps": [{"operation": "smooth", "radius": -1}]}},
    ],
)
def test_invalid_preview_is_rejected(client: TestClient, env: Env, changes: dict[str, Any]) -> None:
    response = client.post(PATH, json=BODY | changes)
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert "private-operation" not in response.text
    assert "unknown-source" not in response.text
    assert env.repo.rows == {}


def test_bbox_overflow_is_a_generic_422(
    client: TestClient, env: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    def overflow(*args: object) -> None:
        raise OverflowError("private bbox diagnostic")

    monkeypatch.setattr(geo_0901_previa, "AoiRequest", overflow)
    response = client.post(PATH, json=BODY)
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert "private bbox diagnostic" not in response.text
    assert env.repo.rows == {}


@pytest.mark.parametrize("key", ["cache_tenant", "tenant_id", "organization_id", "project_id"])
def test_extra_keys_use_redacted_validation_response(
    client: TestClient, env: Env, key: str
) -> None:
    response = client.post(PATH, json=BODY | {key: "private-value"})
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["detail"] == "Um ou mais campos não atendem ao contrato."
    assert key not in response.text and "private-value" not in response.text
    assert str(PROJECT) not in response.text
    assert env.repo.rows == {}


def test_preview_builds_payload_and_scopes_idempotency(client: TestClient, env: Env) -> None:
    headers = {"Idempotency-Key": KEY}
    response = client.post(PATH, json=BODY, headers=headers)
    assert response.status_code == 202
    accepted = response.json()
    assert set(accepted) == {"job_id", "state", "progress_phase"}
    assert KEY not in response.text
    row = env.repo.rows[UUID(accepted["job_id"])]
    assert row.job_type == "prepare_preview" and row.queue == "cpu"
    assert row.tenant_id == derive_uuid7("tenant", env.tenant)
    assert row.job.organization_id == derive_uuid7("organization", "org")
    assert row.job.project_id == derive_uuid7("project", str(PROJECT))
    assert row.job.idempotency_key == f"{PROJECT}:{KEY}"
    assert row.payload == BODY | {"cache_tenant": env.tenant, "project_id": str(PROJECT)}
    assert client.post(PATH, json=BODY, headers=headers).json() == accepted
    conflict = client.post(PATH, json=BODY | {"zoom": 1}, headers=headers)
    assert conflict.status_code == 409 and KEY not in conflict.text
    other = client.post(f"/projects/{OTHER_PROJECT}/previews", json=BODY, headers=headers)
    assert other.status_code == 202 and other.json()["job_id"] != accepted["job_id"]
    assert env.queue.sent == [(row.job_id, "cpu"), (UUID(other.json()["job_id"]), "cpu")]


def test_omitted_key_creates_distinct_jobs(client: TestClient, env: Env) -> None:
    first = client.post(PATH, json=BODY)
    second = client.post(PATH, json=BODY)
    assert first.status_code == second.status_code == 202
    assert first.json()["job_id"] != second.json()["job_id"]
    for row in env.repo.rows.values():
        project, key = row.job.idempotency_key.split(":")
        assert project == str(PROJECT)
        assert UUID(key).version == 4


def test_bad_idempotency_key_is_redacted(client: TestClient, env: Env) -> None:
    response = client.post(PATH, json=BODY, headers={"Idempotency-Key": "bad key"})
    assert response.status_code == 422
    assert "bad key" not in response.text
    assert env.repo.rows == {}


def test_generic_jobs_route_refuses_preview_payload(client: TestClient, env: Env) -> None:
    body = BODY | {"cache_tenant": "tenant-a", "project_id": str(PROJECT)}
    response = client.post(
        f"/projects/{PROJECT}/jobs",
        json={"job_type": "prepare_preview", "payload": body},
        headers={"Idempotency-Key": KEY},
    )
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert env.repo.rows == {}
