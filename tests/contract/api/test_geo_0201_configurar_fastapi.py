"""Contrato GEO-0201: healthcheck, OpenAPI e erros HTTP."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails

pytestmark = pytest.mark.contract_api

client = TestClient(app)
HEALTH_PATHS = ("/health", "/v1/health", "/api/v1/health")
ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("path", HEALTH_PATHS)
def test_healthcheck_returns_ok_json(path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "version", "timestamp"}
    assert body["status"] == "ok"
    assert body["version"] == app.version
    assert datetime.fromisoformat(body["timestamp"]).tzinfo is not None


def test_openapi_and_docs_enabled() -> None:
    spec = client.get("/openapi.json")
    assert spec.status_code == 200
    document = spec.json()
    assert document["openapi"].startswith("3.")
    assert client.get("/docs").status_code == 200
    for path in HEALTH_PATHS:
        responses = document["paths"][path]["get"]["responses"]
        assert responses["200"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/HealthResponse"
        }
        assert responses["default"]["content"]["application/problem+json"]["schema"] == (
            ProblemDetails.model_json_schema()
        )


def test_openapi_matches_versioned_artifact() -> None:
    assert app.openapi() == json.loads((ROOT / "openapi.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("method", "path", "status"), [("GET", "/v1/unknown", 404), ("POST", "/v1/health", 405)]
)
def test_routing_errors_use_problem_details(method: str, path: str, status: int) -> None:
    response = client.request(method, path)
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    problem = ProblemDetails.model_validate(response.json())
    assert problem.status == status
    assert problem.code == f"HTTP_{status}"
    if status == 405:
        assert response.headers["allow"] == "GET"


@pytest.fixture
def error_client() -> TestClient:
    test_app = FastAPI()
    test_app.exception_handlers.update(app.exception_handlers)

    @test_app.get("/number/{value}")
    async def read_number(value: int) -> int:
        return value

    @test_app.get("/unavailable")
    async def unavailable() -> None:
        raise HTTPException(503, detail="private exception detail", headers={"Retry-After": "10"})

    @test_app.get("/failure")
    async def fail() -> None:
        raise RuntimeError("private exception detail")

    return TestClient(test_app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("path", "status", "code", "private_detail"),
    [
        ("/number/private-input", 422, "VALIDATION_FAILED", "private-input"),
        ("/unavailable", 503, "HTTP_503", "private exception detail"),
        ("/failure", 500, "INTERNAL_ERROR", "private exception detail"),
    ],
)
def test_global_errors_are_sanitized(
    error_client: TestClient, path: str, status: int, code: str, private_detail: str
) -> None:
    response = error_client.get(path)
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    assert private_detail not in response.text
    problem = ProblemDetails.model_validate(response.json())
    assert problem.status == status
    assert problem.code == code
    if status == 503:
        assert response.headers["retry-after"] == "10"
