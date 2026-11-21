"""Contrato GEO-0201@0.1: healthcheck e OpenAPI do scaffold FastAPI."""

from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app

pytestmark = pytest.mark.contract_api

client = TestClient(app)


def test_healthcheck_returns_ok_json() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "version", "timestamp"}
    assert body["status"] == "ok"
    assert body["version"]
    assert datetime.fromisoformat(body["timestamp"]).tzinfo is not None


def test_openapi_and_docs_enabled() -> None:
    spec = client.get("/openapi.json")
    assert spec.status_code == 200
    document = spec.json()
    assert document["openapi"].startswith("3.")
    assert list(document["paths"]) == ["/health"]
    assert client.get("/docs").status_code == 200


def test_no_versioned_routes_in_scaffold() -> None:
    assert not any(path.startswith("/v1") or "/api/v1" in path for path in app.openapi()["paths"])
