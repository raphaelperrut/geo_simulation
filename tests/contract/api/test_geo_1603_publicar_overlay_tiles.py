"""GEO-1603 public contract and opt-in PostGIS publication-to-read integration."""

import json
import os
import secrets
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, FormatChecker

from apps.api import geo_1603_publication_wiring as wiring
from apps.api.dependencies import Principal, get_principal
from apps.api.main import app
from apps.api.routes import geo_1603_publicar_overlay_tiles as routes
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresPublications,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import PublicationScope
from contexts.processing.tests.geo.test_geo_1603_publicar_overlay_tiles import make_cog
from contexts.storage.adapters import local_disk_object_store as disk
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactService
from contexts.storage.application.ports import ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import TransactionManager
from infra.postgres.bootstrap.geo_0202_configurar_postgresql_postgis import bootstrap

pytestmark = pytest.mark.contract_api
CONTRACTS = Path(__file__).resolve().parents[3] / "05-contracts/schemas"
PROJECT = uuid4()
PNG = b"\x89PNG\r\n\x1a\n" + b"fixture"


def validator(name: str) -> Draft202012Validator:
    return Draft202012Validator(
        json.loads((CONTRACTS / f"{name}.schema.json").read_text()),
        format_checker=FormatChecker(),
    )


def test_event_contract_rejects_secrets_paths_and_bad_version() -> None:
    examples = CONTRACTS.parent / "examples"
    event = json.loads((examples / "valid/tile-set-published.json").read_text())
    invalid = json.loads((examples / "invalid/tile-set-published.json").read_text())
    contract = validator("tile-set-published")
    contract.validate(event)
    assert not contract.is_valid(event | {"storage_uri": "internal"})
    assert not contract.is_valid(event | {"reload_token": "private"})
    assert not contract.is_valid(event | {"version": "../other"})
    assert not contract.is_valid(invalid)


def test_signed_tile_expiry_tampering_cross_tenant_and_no_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(disk, "time", lambda: 1000)
    tenant = routes.local_tenant_id("dev-local")
    limits = StorageLimits(default_max_bytes=512, allowed_media_types=frozenset({"image/png"}))
    store = disk.LocalDiskObjectStore(tmp_path, limits, signing_key=secrets.token_bytes(32))
    staged = store.put_staged(
        tenant,
        PNG,
        declared_media_type="image/png",
        classification="INTERNAL",
        metadata={},
    )
    uri = store.promote(staged, expected_sha256=staged.sha256)
    token = store.get_signed_url(tenant, uri, 60).split("token=", 1)[1]
    object_id, expiry, signature = token.split(".")
    assert routes.read_signed_tile("dev-local", store, token).body == PNG
    for slug, invalid in [
        ("dev-local", token[:-1] + ("a" if token[-1] != "a" else "b")),
        ("dev-local", f"{object_id}.0{expiry}.{signature}"),
        ("local", token),
        ("dev-local", "../" + token),
    ]:
        with pytest.raises(HTTPException) as error:
            routes.read_signed_tile(slug, store, invalid)
        assert error.value.status_code == 404

    monkeypatch.setattr(disk, "time", lambda: 1060)
    with pytest.raises(HTTPException) as error:
        routes.read_signed_tile("dev-local", store, token)
    assert error.value.status_code == 404
    unsigned = disk.LocalDiskObjectStore(tmp_path, limits)
    with pytest.raises(ObjectStoreError):
        unsigned.get_signed_url(tenant, uri, 60)


@pytest.mark.integration_database
@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1",
    reason="PENDING_CI_RUN: dedicated PostgreSQL/PostGIS scaffold required",
)
def test_publish_retry_scope_and_read_via_real_index(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bootstrap()
    monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", str(tmp_path))
    signing_key = secrets.token_hex(32)
    monkeypatch.setenv("GEO_TILE_SIGNING_KEY", signing_key)
    monkeypatch.setattr(app.state, "dev_local_auth", True, raising=False)
    connections = wiring._connections()
    records = JobArtifactRepository(TransactionManager(connections))
    limits = StorageLimits(default_max_bytes=1 << 20, allowed_media_types=frozenset({"image/tiff"}))
    tenant = routes.local_tenant_id("dev-local")
    with TestClient(app, client=("127.0.0.1", 1024), follow_redirects=False) as client:
        created = client.post("/api/v1/projects", json={"name": "GEO-1603"})
        assert created.status_code == 201
        project = created.json()["project_id"]
        artifact = JobArtifactService(disk.LocalDiskObjectStore(tmp_path, limits), records)
        overlay = artifact.persist_job_artifact(
            tenant,
            UUID(project),
            uuid4(),
            "overlay",
            make_cog(),
            "image/tiff",
            "INTERNAL",
        )
        path = f"/api/v1/overlays/{overlay.artifact_id}/publish"
        assert client.post(path, json={"project_id": str(PROJECT)}).status_code == 404
        assert (
            client.post(path, json={"project_id": project, "tileset_key": "../tiles"}).status_code
            == 422
        )

        # Fault after a cache write. Compensation leaves the COG and permits a second attempt.
        real_put = wiring.JobArtifactStorage.put_tile

        def fail_after_write(self: wiring.JobArtifactStorage, *args: Any) -> tuple[str, str]:
            real_put(self, *args)
            raise ObjectStoreError("injected write failure")

        objects = tmp_path / str(tenant) / "objects"
        before = set(objects.iterdir())
        with monkeypatch.context() as fault:
            fault.setattr(wiring.JobArtifactStorage, "put_tile", fail_after_write)
            assert client.post(path, json={"project_id": project}).status_code == 503
        assert set(objects.iterdir()) == before

        scope = PublicationScope(tenant, "dev-local", UUID(project), "dev-local")
        with PostgresPublications(connections, 1).lock(scope):
            assert client.post(path, json={"project_id": project}).status_code == 429

        published = client.post(path, json={"project_id": project})
        assert published.status_code == 200
        body = published.json()
        assert published.headers["etag"] == f'"{body["version"]}"'
        files = set(objects.iterdir())
        repeated = client.post(path, json={"project_id": project})
        assert repeated.status_code == 200
        assert repeated.json()["tileset_id"] == body["tileset_id"]
        assert repeated.json()["version"] == body["version"]
        assert set(objects.iterdir()) == files

        tile_url = body["url"].format(z=0, x=0, y=0)
        redirect = client.get(tile_url)
        assert redirect.status_code == 307
        data = client.get(redirect.headers["location"])
        assert data.status_code == 200
        assert data.content.startswith(b"\x89PNG\r\n\x1a\n")
        assert data.headers["etag"] == redirect.headers["etag"]
        assert client.get(body["url"].format(z=25, x=0, y=0)).status_code == 400
        assert client.get(body["url"].format(z=1, x=0, y=0)).status_code == 404
        monkeypatch.delenv("GEO_TILE_SIGNING_KEY")
        assert client.get(tile_url).status_code == 503

        async def other_tenant() -> Principal:
            return Principal("local-user", "local")

        monkeypatch.setitem(app.dependency_overrides, get_principal, other_tenant)
        monkeypatch.setenv("GEO_TILE_SIGNING_KEY", signing_key)
        assert client.post(path, json={"project_id": project}).status_code == 404
        assert client.get(tile_url).status_code == 404
        assert client.get(redirect.headers["location"]).status_code == 404

        with connections.connect("local") as db:
            assert db.execute(
                "SELECT state, version FROM overlay_publication WHERE asset_id=%s ORDER BY state",
                (overlay.artifact_id,),
            ).fetchall() == [("FAILED", 2), ("PUBLISHED", 2)]
            events = db.execute(
                "SELECT envelope FROM overlay_publication_outbox WHERE tileset_id=%s",
                (body["tileset_id"],),
            ).fetchall()
            assert len(events) == 1
            envelope = events[0][0]
            validator("event-envelope").validate(envelope)
            validator("tile-set-published").validate(envelope["payload"])
            assert envelope["event_type"] == "TileSetPublished"
            assert envelope["aggregate_version"] == 2
            assert envelope["payload"]["version"] == body["version"]
            run = db.execute(
                "SELECT status, lineage FROM run_registry WHERE run_id=%s",
                (body["run_id"],),
            ).fetchone()
            assert run is not None and run[0] == "SUCCEEDED"
            assert json.loads(run[1])["correlation_id"] == envelope["correlation_id"]
