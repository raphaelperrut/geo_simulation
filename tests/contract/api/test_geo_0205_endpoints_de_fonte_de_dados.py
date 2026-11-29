"""Contrato HTTP e DTOs de fontes do Catalog (GEO-0205)."""

import os
from dataclasses import replace
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from pydantic import ValidationError

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes.geo_0205_endpoints_de_fonte_de_dados import _new_source_id
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from apps.api.schemas.geo_0205_endpoints_de_fonte_de_dados import (
    LocalMosaicCreate,
    RemoteSourceCreate,
)
from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.domain.data_source import Scope
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = pytest.mark.contract_api

SOURCE_METADATA = {
    "provider_id": "example-provider",
    "provider_policy_id": "example-policy",
    "epsg": 3857,
    "transform": [1, 0, 0, 0, -1, 256],
    "bounds": [0, 0, 256, 256],
    "nodata": {"mode": "ALPHA"},
}

WMS_PAYLOAD = {**SOURCE_METADATA, "kind": "WMS", "url": "https://maps.example.com/wms"}
MOSAIC_PAYLOAD = {**SOURCE_METADATA, "kind": "LOCAL_MOSAIC", "path": "imagery/mosaic.tif"}


@pytest.mark.parametrize(
    ("kind", "url"),
    [
        ("WMS", "https://maps.example.com/wms?service=WMS"),
        ("WMTS", "http://tiles.example.com/wmts"),
        ("XYZ", "https://tiles.example.com/{z}/{x}/{y}.png"),
    ],
)
def test_remote_registration_preserves_kind_and_url(kind: str, url: str) -> None:
    source = RemoteSourceCreate.model_validate({**SOURCE_METADATA, "kind": kind, "url": url})

    assert source.kind == kind
    assert source.url == url


def test_local_mosaic_registration_accepts_relative_path() -> None:
    source = LocalMosaicCreate.model_validate(MOSAIC_PAYLOAD)

    assert source.kind == "LOCAL_MOSAIC"
    assert source.path == "imagery/mosaic.tif"


@pytest.mark.parametrize(
    ("schema", "payload", "wrong_kind"),
    [
        (RemoteSourceCreate, WMS_PAYLOAD, "LOCAL_MOSAIC"),
        (LocalMosaicCreate, MOSAIC_PAYLOAD, "WMS"),
    ],
)
def test_registration_rejects_kind_from_other_schema(
    schema: type[RemoteSourceCreate | LocalMosaicCreate],
    payload: dict[str, object],
    wrong_kind: str,
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**payload, "kind": wrong_kind})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        (("kind",), "literal_error")
    ]


@pytest.mark.parametrize("kind", ["WMS", "WMTS", "XYZ"])
@pytest.mark.parametrize(
    "url",
    [
        "file:///imagery/mosaic.tif",
        "gopher://maps.example.com/wms",
        "https://user@maps.example.com/wms",
        "imagery/mosaic.tif",
    ],
)
def test_remote_registration_rejects_invalid_url(kind: str, url: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        RemoteSourceCreate.model_validate({**SOURCE_METADATA, "kind": kind, "url": url})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        (("url",), "value_error")
    ]


@pytest.mark.parametrize(
    ("schema", "kind", "wrong_location", "required_location"),
    [
        (RemoteSourceCreate, "WMS", "path", "url"),
        (LocalMosaicCreate, "LOCAL_MOSAIC", "url", "path"),
    ],
)
def test_registration_requires_location_field_for_kind(
    schema: type[RemoteSourceCreate | LocalMosaicCreate],
    kind: str,
    wrong_location: str,
    required_location: str,
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**SOURCE_METADATA, "kind": kind, wrong_location: "unused"})

    assert {(error["loc"], error["type"]) for error in exc_info.value.errors()} == {
        ((required_location,), "missing"),
        ((wrong_location,), "extra_forbidden"),
    }


@pytest.mark.parametrize(
    ("schema", "payload"), [(RemoteSourceCreate, WMS_PAYLOAD), (LocalMosaicCreate, MOSAIC_PAYLOAD)]
)
@pytest.mark.parametrize(
    "field",
    ["tenant_id", "organization_id", "created_at", "owner", "license_text_hash", "source_id"],
)
def test_registration_rejects_server_fields(
    schema: type[RemoteSourceCreate | LocalMosaicCreate], payload: dict[str, object], field: str
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**payload, field: "client-value"})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        ((field,), "extra_forbidden")
    ]


def _assert_problem(response: Response, status: int) -> None:
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    assert ProblemDetails.model_validate(response.json()).status == status


@pytest.mark.parametrize("prefix", ["", "/api/v1", "/v1"])
@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("GET", "", None),
        ("POST", "/remote", WMS_PAYLOAD),
        ("POST", "/local-mosaic", MOSAIC_PAYLOAD),
        ("GET", f"/{uuid4()}/policy", None),
    ],
)
def test_routes_require_server_authentication(
    prefix: str, method: str, path: str, payload: dict[str, object] | None
) -> None:
    response = TestClient(app).request(
        method,
        f"{prefix}/data-sources{path}",
        json=payload,
        headers={"X-Tenant-ID": "local", "X-Principal-ID": "user"},
        params={"tenant_id": "local", "principal_id": "user"},
    )
    _assert_problem(response, 401)
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.fixture
def principal() -> Principal:
    return Principal("test-principal", str(uuid4()))


@pytest.fixture
def authenticated_client(monkeypatch: pytest.MonkeyPatch, principal: Principal) -> TestClient:
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "local")
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: principal)
    return TestClient(app)


@pytest.mark.parametrize(
    "url",
    [
        "http://maps.example.com/wms",
        "https://127.0.0.1/",
        "https://169.254.169.254/",
        "https://[::1]/",
    ],
)
def test_remote_registration_rejects_unsafe_url(authenticated_client: TestClient, url: str) -> None:
    response = authenticated_client.post("/data-sources/remote", json={**WMS_PAYLOAD, "url": url})
    _assert_problem(response, 422)
    assert url not in response.text


def test_mosaic_registration_fails_without_root(
    authenticated_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("GEO_MOSAIC_ROOT", raising=False)
    _assert_problem(
        authenticated_client.post("/data-sources/local-mosaic", json=MOSAIC_PAYLOAD), 422
    )


def test_mosaic_registration_rejects_paths_outside_tenant(
    authenticated_client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("GEO_MOSAIC_ROOT", str(tmp_path))
    tenant_root = tmp_path / "local"
    tenant_root.mkdir()
    other_tenant = tmp_path / "other"
    other_tenant.mkdir()
    outside = other_tenant / "mosaic.tif"
    outside.touch()
    (tenant_root / "escape").symlink_to(other_tenant, target_is_directory=True)

    for path in ("../other/mosaic.tif", "escape/mosaic.tif", str(outside), "bad\0name.tif"):
        response = authenticated_client.post(
            "/data-sources/local-mosaic", json={**MOSAIC_PAYLOAD, "path": path}
        )
        _assert_problem(response, 422)
        assert "mosaic.tif" not in response.text
        assert str(tmp_path) not in response.text


@pytest.mark.integration_database
@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1", reason="requires the dedicated CI PostGIS database"
)
def test_source_registration_listing_and_policy_scope(
    authenticated_client: TestClient,
    principal: Principal,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    setup.bootstrap()
    monkeypatch.setenv("GEO_MOSAIC_ROOT", str(tmp_path))
    directory = tmp_path / "local" / "imagery"
    directory.mkdir(parents=True)
    (directory / "mosaic.tif").touch()

    remote = authenticated_client.post("/api/v1/data-sources/remote", json=WMS_PAYLOAD)
    mosaic = authenticated_client.post(
        "/v1/data-sources/local-mosaic", json={**MOSAIC_PAYLOAD, "path": "./imagery//mosaic.tif"}
    )
    assert remote.status_code == mosaic.status_code == 201
    remote_id = UUID(remote.json()["data_source_id"])
    mosaic_id = UUID(mosaic.json()["data_source_id"])
    assert remote_id.version == mosaic_id.version == 7
    assert set(remote.json()) == {"data_source_id", "kind", "provider_id"}

    foreign_ids = [_new_source_id(), _new_source_id()]
    foreign_scopes = [Scope("other", principal.organization_id), Scope("local", "other-org")]
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    with transactions.transaction("local") as connection:
        repository = DataSourceRepository(connection)
        persisted = repository.open(Scope("local", principal.organization_id), mosaic_id)
        assert persisted is not None
        assert persisted.location == "imagery/mosaic.tif"
        assert persisted.source_id == str(mosaic_id)
        repository.save(replace(persisted, license_text_hash="a" * 64))
        for source_id, scope in zip(foreign_ids, foreign_scopes, strict=True):
            repository.save(
                replace(
                    persisted,
                    scope=scope,
                    source_id=str(source_id),
                    data_source_id=source_id,
                )
            )

    response = authenticated_client.get("/data-sources?kind=WMS&limit=1&offset=0")
    assert response.status_code == 200
    assert response.json() == [remote.json()]
    assert {
        source["data_source_id"] for source in authenticated_client.get("/data-sources").json()
    } == {str(remote_id), str(mosaic_id)}
    assert authenticated_client.get(f"/data-sources/{remote_id}/policy").json() == {
        "provider_policy_id": WMS_PAYLOAD["provider_policy_id"],
        "provider_id": WMS_PAYLOAD["provider_id"],
        "license_text_hash": None,
    }
    assert authenticated_client.get(f"/data-sources/{mosaic_id}/policy").json() == {
        "provider_policy_id": MOSAIC_PAYLOAD["provider_policy_id"],
        "provider_id": MOSAIC_PAYLOAD["provider_id"],
        "license_text_hash": "a" * 64,
    }
    for source_id in [*foreign_ids, uuid4()]:
        _assert_problem(authenticated_client.get(f"/data-sources/{source_id}/policy"), 404)
