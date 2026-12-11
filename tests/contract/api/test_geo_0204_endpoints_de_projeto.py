"""Contrato HTTP de Projects e persistência do arquivamento."""

from __future__ import annotations

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from contexts.projects.adapters.persistence.project_repository import ProjectRepository
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = pytest.mark.contract_api
PREFIXES = ("", "/api/v1", "/v1")
PROJECT_ID = str(uuid4())


def _assert_problem(response: Response, status: int, code: str) -> None:
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    problem = ProblemDetails.model_validate(response.json())
    assert problem.status == status
    assert problem.code == code
    assert problem.type == f"urn:geosim:problem:v1:{code.lower()}"
    assert "tenant_local" not in response.text


@pytest.mark.parametrize("prefix", PREFIXES)
@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("POST", "/projects", {"name": "Projeto"}),
        ("GET", "/projects", None),
        ("GET", f"/projects/{PROJECT_ID}", None),
        ("PATCH", f"/projects/{PROJECT_ID}", {"name": "Novo nome"}),
        ("POST", f"/projects/{PROJECT_ID}/archive", None),
    ],
)
def test_each_route_requires_server_authentication(
    prefix: str, method: str, path: str, payload: dict[str, str] | None
) -> None:
    response = TestClient(app).request(
        method,
        prefix + path,
        json=payload,
        headers={
            "Authorization": "Bearer unverified",
            "X-Tenant-ID": "local",
            "X-Principal-ID": "user",
        },
        params={"tenant_id": "local", "principal_id": "user"},
    )
    _assert_problem(response, 401, "HTTP_401")
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.fixture
def principal() -> Principal:
    return Principal("test-principal", str(uuid4()))


@pytest.fixture
def authenticated_client(monkeypatch: pytest.MonkeyPatch, principal: Principal) -> TestClient:
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "local")
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: principal)
    return TestClient(app)


def test_tenant_without_principal_is_unauthorized(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "local")
    _assert_problem(TestClient(app).get("/projects"), 401, "HTTP_401")


@pytest.mark.parametrize(
    "field", ["tenant_id", "organization_id", "created_at", "owner", "project_id", "archived_at"]
)
@pytest.mark.parametrize(
    ("method", "path"), [("POST", "/projects"), ("PATCH", f"/projects/{PROJECT_ID}")]
)
def test_project_write_rejects_server_fields(
    authenticated_client: TestClient, method: str, path: str, field: str
) -> None:
    response = authenticated_client.request(method, path, json={"name": "Projeto", field: "x"})
    _assert_problem(response, 422, "VALIDATION_FAILED")


@pytest.mark.parametrize("query", ["limit=0", "limit=201", "offset=-1", "offset=10001"])
def test_rejects_out_of_bounds_pagination(authenticated_client: TestClient, query: str) -> None:
    response = authenticated_client.get(f"/projects?{query}")
    _assert_problem(response, 422, "VALIDATION_FAILED")


@pytest.mark.integration_database
@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1", reason="requires the dedicated CI PostGIS database"
)
def test_projects_accept_dev_local_tenant(monkeypatch: pytest.MonkeyPatch) -> None:
    setup.bootstrap()
    monkeypatch.setitem(
        app.dependency_overrides, get_principal, lambda: Principal("dev-local", "dev-local")
    )
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "dev-local")
    client = TestClient(app, headers={"X-Tenant-ID": "outro"})
    params = {"tenant_id": "outro"}

    assert client.get("/projects", params=params).status_code == 200
    created = client.post("/projects", params=params, json={"name": "Projeto local"})
    assert created.status_code == 201


@pytest.mark.integration_database
@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1", reason="requires the dedicated CI PostGIS database"
)
def test_project_lifecycle_and_scope(
    authenticated_client: TestClient, principal: Principal
) -> None:
    setup.bootstrap()
    client = authenticated_client
    response = client.post("/api/v1/projects", json={"name": "Projeto"})
    assert response.status_code == 201
    created = response.json()
    project_id = created["project_id"]
    assert created == {"project_id": project_id, "name": "Projeto", "archived_at": None}

    second = client.post("/v1/projects", json={"name": "Segundo"})
    assert second.status_code == 201
    active = second.json()
    ordered = [created, active]
    response = client.get("/v1/projects")
    assert response.status_code == 200
    assert response.json() == ordered
    assert client.get("/projects?limit=1&offset=1").json() == ordered[1:]
    assert client.get(f"/projects/{project_id}").json() == created

    updated = client.patch(f"/v1/projects/{project_id}", json={"name": "Atualizado"})
    assert updated.status_code == 200
    assert updated.json() == {**created, "name": "Atualizado"}

    foreign_tenant_id, foreign_org_id = str(uuid4()), str(uuid4())
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    with transactions.transaction("local") as connection:
        repository = ProjectRepository(connection)
        repository.create(
            Scope("other-tenant", principal.organization_id, foreign_tenant_id), "Outro tenant"
        )
        repository.create(Scope("local", "other-org", foreign_org_id), "Outra organização")
    assert client.get("/projects").json() == [updated.json(), active]
    for inaccessible in (foreign_tenant_id, foreign_org_id, str(uuid4())):
        path = f"/projects/{inaccessible}"
        _assert_problem(client.get(path), 404, "HTTP_404")
        _assert_problem(client.patch(path, json={"name": "Bloqueado"}), 404, "HTTP_404")
        _assert_problem(client.post(f"{path}/archive"), 404, "HTTP_404")

    archived = client.post(f"/api/v1/projects/{project_id}/archive")
    assert archived.status_code == 200
    body = archived.json()
    assert body["archived_at"] is not None
    assert client.post(f"/projects/{project_id}/archive").json() == body
    assert client.get(f"/v1/projects/{project_id}").json() == body
    assert client.get("/api/v1/projects").json() == [active]
    response = client.patch(f"/projects/{project_id}", json={"name": "Bloqueado"})
    _assert_problem(response, 409, "HTTP_409")
    assert client.get(f"/projects/{project_id}").json() == body
