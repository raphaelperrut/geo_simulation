"""E2E GEO-0201@0.2 (VALIDATION_ONLY): healthcheck, OpenAPI e doctor reproduzivel.

Valida o que @0.1 entregou; versionamento e erros globais sao @1.2.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app

pytestmark = [pytest.mark.e2e, pytest.mark.contract_api]

ROOT = Path(__file__).resolve().parents[3]
client = TestClient(app)


def test_healthcheck_e2e() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    body = response.json()
    assert body["status"] == "ok"
    assert datetime.fromisoformat(body["timestamp"]).tzinfo is not None


def test_openapi_describes_health_and_docs_served() -> None:
    document = client.get("/openapi.json").json()
    assert document["openapi"].startswith("3.")
    assert "get" in document["paths"]["/health"]
    assert client.get("/docs").status_code == 200


def test_openapi_is_deterministic_across_requests() -> None:
    assert client.get("/openapi.json").json() == client.get("/openapi.json").json()


def test_existing_doctor_passes_in_reproducible_environment() -> None:
    completed = subprocess.run(
        [sys.executable, "tools/toolchain/doctor.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout[-2000:] + completed.stderr[-2000:]
