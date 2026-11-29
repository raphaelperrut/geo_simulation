"""GEO-0206 HTTP contract. Database isolation is exercised by the PostGIS tests."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from hashlib import sha256
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0206_runregistry_e_estrutura_de_artefatos as routes
from apps.api.schemas.geo_0206_runregistry_e_estrutura_de_artefatos import RunCreate
from contexts.processing.adapters.persistence.geo_0206_runregistry_e_estrutura_de_artefatos import (
    ArtifactReference,
    JsonObject,
    Run,
    RunRegistryRepository,
    RunScope,
)

pytestmark = pytest.mark.contract_api

PAYLOAD = {"workflow_name": "terrain", "workflow_version": "1.0"}
PROJECT_ID = uuid4()
RUN = Run(uuid4(), "QUEUED")
METADATA_BYTES = b'{"workflow_name":"terrain"}'
ARTIFACT = ArtifactReference(
    uuid4(),
    "RUN_METADATA",
    sha256(METADATA_BYTES).hexdigest(),
    len(METADATA_BYTES),
    "application/json",
    f"local/runs/{RUN.run_id}/run_metadata.json",
)
SCOPE = RunScope("local", "org", PROJECT_ID)
RUNS = f"/projects/{PROJECT_ID}/runs"
RUN_URL = f"{RUNS}/{RUN.run_id}"
CONTENT_URL = f"{RUN_URL}/artifacts/{ARTIFACT.artifact_id}/content"


@pytest.mark.parametrize(
    "field",
    [
        "run_id",
        "status",
        "lineage",
        "logical_key",
        "key",
        "path",
        "sha256",
        "size_bytes",
        "media_type",
        "artifact_id",
    ],
)
def test_create_dto_rejects_server_owned_fields(field: str) -> None:
    with pytest.raises(ValidationError) as exc:
        RunCreate.model_validate({**PAYLOAD, field: "../example"})
    assert [(error["loc"], error["type"]) for error in exc.value.errors()] == [
        ((field,), "extra_forbidden")
    ]


@pytest.mark.parametrize("name", ["../file", "logs//1", "logs/..", "logs/1\0", "arbitrary.json"])
def test_repository_rejects_unapproved_names_before_query(name: str) -> None:
    class NoQueries:
        def execute(self, query: str, params: object = None) -> None:
            pytest.fail("Invalid artifact name must never reach SQL")

    with pytest.raises(ValueError, match="Invalid artifact name"):
        RunRegistryRepository(NoQueries(), SCOPE).insert_artifact(RUN.run_id, name)


class ScopedRepositoryStub:
    """Known outcomes for exercising HTTP serialization and error handling."""

    def __init__(self, scope: RunScope) -> None:
        self.scope = scope

    def create_run(
        self, workflow_name: str, workflow_version: str, inputs: JsonObject
    ) -> Run | None:
        assert (workflow_name, workflow_version, inputs) == ("terrain", "1.0", {})
        return self.get_run(RUN.run_id)

    def get_run(self, run_id: UUID) -> Run | None:
        return RUN if self.scope == SCOPE and run_id == RUN.run_id else None

    def list_artifacts(
        self, run_id: UUID, *, limit: int, offset: int
    ) -> list[ArtifactReference] | None:
        if self.get_run(run_id) is None:
            return None
        return [ARTIFACT][offset : offset + limit]

    def get_content(self, run_id: UUID, artifact_id: UUID) -> JsonObject | None:
        if self.get_run(run_id) is None or artifact_id != ARTIFACT.artifact_id:
            return None
        return {"workflow_name": "terrain"}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    @contextmanager
    def fake_repository(scope: RunScope) -> Iterator[ScopedRepositoryStub]:
        yield ScopedRepositoryStub(scope)

    monkeypatch.setattr(routes, "_repository", fake_repository)
    return TestClient(app)


def _authenticate(monkeypatch: pytest.MonkeyPatch, scope: RunScope = SCOPE) -> None:
    async def tenant() -> str:
        return scope.tenant_id

    async def principal() -> Principal:
        return Principal("principal", scope.organization_id)

    monkeypatch.setitem(app.dependency_overrides, get_tenant, tenant)
    monkeypatch.setitem(app.dependency_overrides, get_principal, principal)


def test_routes_require_server_authentication(client: TestClient) -> None:
    for response in (
        client.post(RUNS, json=PAYLOAD),
        client.get(RUN_URL),
        client.get(f"{RUN_URL}/artifacts"),
        client.get(CONTENT_URL),
    ):
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("prefix", ["", "/api/v1", "/v1"])
def test_run_and_artifact_http_contract(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, prefix: str
) -> None:
    _authenticate(monkeypatch)
    response = client.post(prefix + RUNS, json=PAYLOAD)
    assert response.status_code == 201
    assert response.json() == {"run_id": str(RUN.run_id), "status": "QUEUED"}
    assert client.get(prefix + RUN_URL).json() == response.json()

    artifacts_url = f"{prefix}{RUN_URL}/artifacts"
    response = client.get(artifacts_url, params={"limit": 1, "offset": 0})
    assert response.status_code == 200
    assert response.json() == [
        {
            "artifact_id": str(ARTIFACT.artifact_id),
            "artifact_type": "RUN_METADATA",
            "sha256": ARTIFACT.sha256,
            "size_bytes": ARTIFACT.size_bytes,
            "media_type": ARTIFACT.media_type,
        }
    ]
    response = client.get(artifacts_url, params={"offset": 1})
    assert response.status_code == 200
    assert response.json() == []
    response = client.get(prefix + CONTENT_URL)
    assert response.status_code == 200
    assert response.content == METADATA_BYTES
    assert client.get(artifacts_url, params={"limit": 201}).status_code == 422
    assert client.get(artifacts_url, params={"offset": 10_001}).status_code == 422
    response = client.post(prefix + RUNS, json={**PAYLOAD, "logical_key": "../private"})
    assert response.status_code == 422
    assert "../private" not in response.text


@pytest.mark.parametrize("boundary", ["tenant", "organization", "project", "run", "artifact"])
def test_out_of_scope_and_missing_have_identical_404s(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, boundary: str
) -> None:
    _authenticate(monkeypatch)
    missing = client.get(f"{RUNS}/{uuid4()}")
    path = RUN_URL
    if boundary == "tenant":
        _authenticate(monkeypatch, replace(SCOPE, tenant_id="another-tenant"))
    elif boundary == "organization":
        _authenticate(monkeypatch, replace(SCOPE, organization_id="another-organization"))
    elif boundary == "project":
        path = RUN_URL.replace(str(PROJECT_ID), str(uuid4()))
    elif boundary == "run":
        path = f"{RUNS}/{uuid4()}"

    urls = [f"{path}/artifacts/{ARTIFACT.artifact_id}/content"]
    if boundary == "artifact":
        urls = [f"{path}/artifacts/{uuid4()}/content"]
    else:
        urls.extend([path, f"{path}/artifacts"])
    assert missing.status_code == 404
    for url in urls:
        response = client.get(url)
        assert response.status_code == 404
        assert response.headers["content-type"] == missing.headers["content-type"]
        assert {k: v for k, v in response.json().items() if k != "correlation_id"} == {
            k: v for k, v in missing.json().items() if k != "correlation_id"
        }
