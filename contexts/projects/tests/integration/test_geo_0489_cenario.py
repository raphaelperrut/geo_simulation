"""GEO-0489: real runtime transactions, HTTP validation and concurrent saves."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.dependencies import Principal, get_principal, get_tenant, new_uuid7
from apps.api.main import app
from apps.api.routes.geo_0489_cenario import _commands
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import EditHistoryRepository
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = [
    pytest.mark.integration_database,
    pytest.mark.skipif(
        os.getenv("GEO0202_TEST_DATABASE") != "1", reason="Dedicated CI PostGIS required"
    ),
]


def test_save_load_scenario(monkeypatch: pytest.MonkeyPatch) -> None:
    setup.bootstrap()
    principal = Principal("actor", "org")
    commands = _commands("local", principal)
    tenant, org = commands.tenant_id, commands.organization_id
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: principal)
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "local")
    client = TestClient(app)
    project, job, asset, run = (uuid4() for _ in range(4))
    artifact = new_uuid7()
    url = f"/api/v1/projects/{project}/scenario"
    base = dict(artifact_id=str(artifact), bbox=[-2, -1, 1, 1], zoom=9, base_layer="geo-xyz")
    body = dict(base_ref=base, view=dict(center=[0, 0], zoom=9, rotation=0))
    history = EditHistoryRepository(commands.transactions, tenant_id=str(tenant))
    session = history.create_session().session_id
    with commands.transactions.transaction("local") as db:
        db.execute(
            "INSERT INTO project(project_id,tenant_id,organization_id,name) "
            "VALUES (%s,'local','org','test')",
            (project,),
        )
        db.execute(
            "INSERT INTO edit_job(edit_job_id,edit_session_id,tenant_id,organization_id,"
            "project_id,operation_kind,status,version) "
            "VALUES (%s,%s,%s,%s,%s,'ADD','APPLIED',1)",
            (job, str(session), tenant, org, project),
        )
        db.execute(
            "INSERT INTO run_registry(run_id,project_id,lineage) VALUES (%s,%s,'scenario')",
            (run, project),
        )
        db.execute(
            """INSERT INTO overlay_publication(tileset_id,tenant_id,organization_id,
               project_id,actor_id,asset_id,tileset_key,cog_sha256,run_id,correlation_id,
               state,version,manifest)
               VALUES (%s,%s,'org',%s,'actor',%s,'xyz-rgba-v1',%s,%s,%s,'PUBLISHED',2,'{}')""",
            (uuid4(), tenant, project, asset, "a" * 64, run, uuid4()),
        )
        db.execute(
            """INSERT INTO job_artifact VALUES
               (%s,%s,%s,%s,'patch','GEOTIFF','base',%s,1,'image/tiff','ephemeral',now())""",
            (artifact, tenant, project, job, "b" * 64),
        )
        assert db.execute("""SELECT has_table_privilege('scenario_snapshot','UPDATE'),
            has_table_privilege('scenario_snapshot','DELETE')""").fetchone() == (False, False)
    assert client.get(url).status_code == 404
    for method in ("GET", "POST"):
        assert (
            client.request(method, url.replace(str(project), project.hex), json=body).status_code
            == 422
        )
    assert client.post(url, json=dict(body, layers=[])).status_code == 422
    assert (
        client.post(url, json=dict(body, base_ref=dict(base, artifact_id="x" * 20000))).status_code
        == 422
    )
    revisions = []
    for i in range(2):
        revision = history.append(
            session,
            expected_version=i + 1,
            model_id=f"m{i}",
            params={"n": i},
            before_ref="base",
            after_ref=str(asset),
            mask_ref="mask",
        )
        revisions.append(str(revision.revision_id))
        payload = json.dumps({"revision_id": revisions[-1]})
        with commands.transactions.transaction("local") as db:
            db.execute(
                "INSERT INTO editing_outbox(event_id,edit_job_id,event_type,payload,input_hash) "
                "VALUES (%s,%s,'EditRevisionAccepted',%s,%s)",
                (uuid4(), job, payload, sha256(payload.encode()).hexdigest()),
            )

    def save(_: int) -> dict[str, object]:
        response = client.post(url, json=body)
        assert response.status_code == 201
        return dict(response.json())

    with ThreadPoolExecutor(2) as pool:
        versions = list(pool.map(save, range(2)))
    assert {v["version"] for v in versions} == {1, 2}
    loaded = client.get(url).json()
    assert loaded["version"] == 2 and loaded["hash"] == versions[0]["hash"] == versions[1]["hash"]
    layers = loaded["layers"]
    assert all(layer.pop("available") for layer in layers)
    assert layers == versions[0]["layers"] == versions[1]["layers"]
    assert [layer["revision_id"] for layer in layers] == revisions
    for i, layer in enumerate(layers):
        assert layer["lineage"] == revisions[:i]
        assert layer["model_id"] == f"m{i}" and layer["params"] == {"n": i}
        assert layer["mask_ref"] == "mask" and layer["overlay_id"] == str(asset)
    with commands.transactions.transaction("local") as db:
        db.execute(
            """INSERT INTO job_artifact_tombstone VALUES
            (%s,%s,%s,%s,'patch',%s,%s,'ephemeral','DELETED','cleanup','scenario-test','owner',now(),now(),now())""",
            (artifact, tenant, project, job, "b" * 64, "c" * 64),
        )
    missing = client.get(url).json()
    assert not missing["base_ref"]["available"] and not any(
        r["available"] for r in missing["layers"]
    )
    assert missing["hash"] == loaded["hash"]
    assert client.post(f"/projects/{project}/archive").status_code == 200
    assert client.post(url, json=body).status_code == 409
    assert client.get(url).status_code == 200
    for other, organization in (("dev-local", "org"), ("local", "another")):
        monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda other=other: other)
        monkeypatch.setitem(
            app.dependency_overrides,
            get_principal,
            lambda organization=organization: Principal("actor", organization),
        )
        assert client.get(url).status_code == client.post(url, json=body).status_code == 404
