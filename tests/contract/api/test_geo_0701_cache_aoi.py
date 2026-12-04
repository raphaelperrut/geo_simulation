"""GEO-0701 HTTP contract: AOI cache preload, status, purge and local development."""

import ast
import json
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient

import apps.api.main as api
from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0701_cache_aoi as routes
from apps.api.routes.geo_0701_cache_aoi import AoiCacheService, CacheSource
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0701_cache_aoi import TransientFetchError

pytestmark = pytest.mark.contract_api

T0 = datetime(2026, 1, 1, tzinfo=UTC)
TENANT_A = "tenant-a"
TENANT_B = "tenant-b"
BBOX = [-10.0, -10.0, 10.0, 10.0]
BODY: dict[str, Any] = {"source_id": "osm", "bbox": BBOX, "zoom": 2}
SECRET = "SECRETKEY"
TEMPLATE = f"https://user:pass@tiles.example.com/{{z}}/{{x}}/{{y}}.png?key={SECRET}&style=sat"
REAL_TEMPLATE = f"https://tiles.example.com/{{z}}/{{x}}/{{y}}.png?key={SECRET}"
GOOGLE = "provider-policy.google-satellite"


class Clock:
    def __init__(self) -> None:
        self.current = T0

    def now(self) -> datetime:
        return self.current


class Sleeper:
    def sleep(self, seconds: float) -> None:
        pass


class Fetcher:
    def __init__(self) -> None:
        self.calls: list[TileAddress] = []
        self.fail: set[TileAddress] = set()
        self._lock = threading.Lock()

    def fetch_tile(self, address: TileAddress) -> bytes:
        with self._lock:
            self.calls.append(address)
        if address in self.fail:
            raise TransientFetchError("down")
        return f"{address.z}-{address.x}-{address.y}".encode()


class Store:
    def __init__(self) -> None:
        self.data: dict[str, bytes] = {}
        self.expired_calls: list[datetime] = []
        self.fail_delete = False

    def put_tile(self, key: str, content: bytes) -> None:
        self.data[key] = content

    def get_tile(self, key: str) -> bytes | None:
        return self.data.get(key)

    def touch(self, key: str, *, at: datetime | None = None) -> None:
        pass

    def list_expired(self, now: datetime) -> tuple[str, ...]:
        self.expired_calls.append(now)
        return ()

    def delete(self, key: str) -> None:
        self.data.pop(key, None)

    def delete_tenant(self, tenant: str) -> int:
        if self.fail_delete:
            raise OSError("/srv/secret/disk/path")
        keys = [k for k in self.data if k.startswith(f"{tenant}/")]
        for key in keys:
            del self.data[key]
        return len(keys)


class Env:
    def __init__(self) -> None:
        self.clock = Clock()
        self.store = Store()
        self.fetcher = Fetcher()
        self.pending: list[Callable[[], None]] = []
        self.manual = False
        self.tenant = TENANT_A
        self.service = self.build()

    def spawn(self, task: Callable[[], None]) -> None:
        if self.manual:
            self.pending.append(task)
        else:
            task()

    def build(
        self, owner: frozenset[str] = frozenset(), policy: str | None = "p", source: str = "osm"
    ) -> AoiCacheService:
        return AoiCacheService(
            store=self.store,
            sources={source: CacheSource(TEMPLATE, policy)},
            fetchers={source: self.fetcher},
            owner_exception_source_ids=owner,
            catalog=SourcePolicyCatalog.default(),
            clock=self.clock,
            sleeper=Sleeper(),
            spawn=self.spawn,
        )


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch) -> Env:
    current = Env()

    async def tenant() -> str:
        return current.tenant

    async def principal() -> Principal:
        return Principal("principal", "org")

    monkeypatch.setitem(app.dependency_overrides, get_tenant, tenant)
    monkeypatch.setitem(app.dependency_overrides, get_principal, principal)
    monkeypatch.setitem(
        app.dependency_overrides, routes.get_aoi_cache_service, lambda: current.service
    )
    return current


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _post(client: TestClient, body: dict[str, Any] | None = None, project: str = "p1") -> Any:
    return client.post(f"/projects/{project}/aoi-cache/preloads", json=body or BODY)


def _status(client: TestClient, preload_id: str, project: str = "p1") -> Any:
    return client.get(f"/projects/{project}/aoi-cache/preloads/{preload_id}")


def test_requires_server_authentication(client: TestClient) -> None:
    assert _post(client).status_code == 401
    assert client.get("/projects/p1/aoi-cache/preloads/x").status_code == 401
    delete = client.delete("/aoi-cache")
    assert delete.status_code == 401
    assert delete.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    ("flag", "bind", "peer", "allowed"),
    [
        (None, "127.0.0.1", "127.0.0.1", False),
        ("true", "127.0.0.1", "127.0.0.1", False),
        ("yes", "127.0.0.1", "127.0.0.1", False),
        ("TRUE", "127.0.0.1", "127.0.0.1", False),
        (" 1 ", "127.0.0.1", "127.0.0.1", False),
        ("1", "127.0.0.1", "192.0.2.10", False),
        ("1", "localhost", "127.0.0.1", True),
        ("1", "::1", "::1", True),
        ("1", "::1", "::ffff:127.0.0.1", True),
        ("1", "::1", "::ffff:7f00:1", True),
    ],
)
def test_local_auth_and_cache_routes(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    flag: str | None,
    bind: str,
    peer: str,
    allowed: bool,
) -> None:
    source = "geo-google-satellite"
    current = Env()
    service = current.build(owner=frozenset({source}), policy=GOOGLE, source=source)
    settings = {"API_HOST": bind}
    if flag is not None:
        settings["GEO_DEV_LOCAL_AUTH"] = flag
    monkeypatch.setattr(api, "os", SimpleNamespace(environ=settings))
    monkeypatch.setattr(routes, "_service", service)

    def run(application: FastAPI, *, host: str, port: int, proxy_headers: bool) -> None:
        assert host == ("127.0.0.1" if bind == "localhost" else bind)
        assert (port, proxy_headers) == (8000, flag != "1")
        # Starlette sets scope["client"] from this argument, without a TCP socket.
        with TestClient(application, client=(peer, 50000)) as local:
            settings["GEO_DEV_LOCAL_AUTH"] = "0" if flag == "1" else "1"
            response = local.post(
                "/projects/p1/aoi-cache/preloads",
                json={**BODY, "source_id": source},
                headers={"X-Forwarded-For": "127.0.0.1", "Host": "localhost"},
            )
            if not allowed:
                assert response.status_code == 401
                assert response.headers["www-authenticate"] == "Bearer"
                assert current.fetcher.calls == [] and current.store.data == {}
                return

            assert response.status_code == 202
            status = _status(local, response.json()["preload_id"])
            assert status.status_code == 200
            assert status.json()["status"] == "complete"
            assert status.json()["provenance"]["source_id"] == source
            assert len(current.fetcher.calls) == len(current.store.data) == 4
            assert all(key.startswith(f"dev-local/p1/{source}/") for key in current.store.data)
            assert local.delete("/aoi-cache").json() == {"deleted": 4}
            assert current.store.data == {}

    monkeypatch.setattr(uvicorn, "run", run)
    api.main()
    warning = "modo de desenvolvimento local ATIVO; não usar em servidor"
    assert caplog.messages.count(warning) == (1 if flag == "1" else 0)


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.0.2.10"])
def test_local_auth_refuses_non_loopback_bind(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, host: str
) -> None:
    settings = {"API_HOST": host, "GEO_DEV_LOCAL_AUTH": "1"}
    monkeypatch.setattr(api, "os", SimpleNamespace(environ=settings))

    def run(*args: Any, **kwargs: Any) -> None:
        pytest.fail("Uvicorn não pode iniciar em bind de rede com modo local ativo.")

    monkeypatch.setattr(uvicorn, "run", run)
    with pytest.raises(SystemExit, match="^1$"):
        api.main()
    assert "Modo local exige API_HOST" in caplog.text
    assert host not in caplog.text


def test_local_auth_refuses_launcher_without_verified_bind(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = {"API_HOST": "127.0.0.1", "GEO_DEV_LOCAL_AUTH": "1"}
    monkeypatch.setattr(api, "os", SimpleNamespace(environ=settings))
    with pytest.raises(RuntimeError, match=r"python -m apps\.api\.main"), TestClient(app):
        pytest.fail("A API iniciou sem validar o bind efetivo.")


@pytest.mark.parametrize("prefix", ["", "/api/v1", "/v1"])
def test_preload_accepted_then_complete_with_provenance_without_credentials(
    env: Env, client: TestClient, prefix: str
) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    response = client.post(f"{prefix}/projects/p1/aoi-cache/preloads", json=BODY)
    assert response.status_code == 202
    assert response.json()["status"] == "running"
    status = _status(client, response.json()["preload_id"]).json()
    assert status["status"] == "complete"
    assert status["expected"] == status["obtained"] == 4
    prov = status["provenance"]
    assert prov["source_id"] == "osm"
    assert prov["owner_exception"] is True
    assert SECRET not in response.text + str(status) and "user:pass" not in str(status)
    assert all(key.startswith(f"{TENANT_A}/p1/osm/") for key in env.store.data)


def test_running_status_has_no_provenance(env: Env, client: TestClient) -> None:
    env.manual = True
    env.service = env.build(owner=frozenset({"osm"}))
    ident = _post(client).json()["preload_id"]
    status = _status(client, ident).json()
    assert status == {
        "preload_id": ident,
        "status": "running",
        "expected": 4,
        "obtained": 0,
        "provenance": None,
    }


def test_invalid_aoi_is_400_and_oversized_is_422(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    bad = {**BODY, "bbox": [10.0, 10.0, -10.0, -10.0]}
    assert _post(client, bad).status_code == 400
    assert _post(client, BODY, project="../x").status_code in {400, 404}
    huge = {**BODY, "bbox": [-170.0, -80.0, 170.0, 80.0], "zoom": 10}
    assert _post(client, huge).status_code == 422
    assert env.fetcher.calls == []
    assert _post(client, {"source_id": "osm"}).status_code == 422


def test_tenant_never_comes_from_the_body(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    assert _post(client, {**BODY, "tenant": TENANT_B}).status_code == 422
    assert _post(client, {**BODY, "url": "https://evil.example/{z}/{x}/{y}"}).status_code == 422
    assert _post(client).status_code == 202
    assert env.store.data and all(k.startswith(f"{TENANT_A}/") for k in env.store.data)


def test_decision_only_by_decide_cache_allowed(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, Any]] = []
    real = routes.decide_cache_allowed  # type: ignore[attr-defined]

    def spy(**kwargs: Any) -> Any:
        calls.append(kwargs)
        return real(**kwargs)

    monkeypatch.setattr(routes, "decide_cache_allowed", spy)
    env.service = env.build(owner=frozenset({"osm"}))
    assert _post(client).status_code == 202
    assert len(calls) == 1 and calls[0]["source_id"] == "osm"
    assert not hasattr(routes, "CacheDecision")
    tree = ast.parse(Path(routes.__file__ or "").read_text("utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert "CacheDecision" not in names


def test_google_with_owner_exception_ok_and_without_exception_is_403(
    env: Env, client: TestClient
) -> None:
    env.service = env.build(owner=frozenset({"google"}), policy=GOOGLE, source="google")
    allowed = _post(client, {**BODY, "source_id": "google"})
    assert allowed.status_code == 202
    ident = allowed.json()["preload_id"]
    prov = _status(client, ident).json()["provenance"]
    assert prov["owner_exception"] is True and prov["license_text_hash"] is None
    env.service = env.build(policy=GOOGLE, source="google")
    denied = _post(client, {**BODY, "source_id": "google"})
    assert denied.status_code == 403
    assert "tiles.example.com" not in denied.text


def test_unknown_source_is_403(env: Env, client: TestClient) -> None:
    assert _post(client, {**BODY, "source_id": "other"}).status_code == 403


def test_one_active_preload_per_tenant_is_429(env: Env, client: TestClient) -> None:
    env.manual = True
    env.service = env.build(owner=frozenset({"osm"}))
    first = _post(client)
    assert first.status_code == 202
    assert _post(client).status_code == 429
    env.tenant = TENANT_B
    assert _post(client).status_code == 202
    env.tenant = TENANT_A
    env.pending[0]()
    assert _status(client, first.json()["preload_id"]).json()["status"] == "complete"
    assert _post(client).status_code == 202


def test_status_is_isolated_by_tenant_and_project(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    ident = _post(client).json()["preload_id"]
    assert _status(client, ident).status_code == 200
    assert _status(client, ident, project="p2").status_code == 404
    env.tenant = TENANT_B
    cross = _status(client, ident)
    assert cross.status_code == 404
    assert _status(client, "missing").status_code == 404
    assert cross.json()["status"] == _status(client, "missing").json()["status"]


def test_deadline_exceeded_is_incomplete_and_resume_fetches_only_missing(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    monkeypatch.setattr(routes, "PRELOAD_DEADLINE_S", 0)
    status = _status(client, _post(client).json()["preload_id"]).json()
    assert status["status"] == "incomplete" and status["obtained"] == 0
    assert status["provenance"] is None and env.fetcher.calls == []
    monkeypatch.undo()
    assert routes.PRELOAD_DEADLINE_S == 600  # type: ignore[attr-defined]


def test_resume_fetches_only_missing_tiles(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    env.fetcher.fail = {TileAddress(2, 1, 1)}
    first = _status(client, _post(client).json()["preload_id"]).json()
    assert first["status"] == "incomplete" and first["obtained"] == 3
    assert first["provenance"] is None
    env.fetcher.calls.clear()
    env.fetcher.fail = set()
    second = _status(client, _post(client).json()["preload_id"]).json()
    assert second["status"] == "complete" and second["obtained"] == 4
    assert env.fetcher.calls == [TileAddress(2, 1, 1)]


def test_expire_idle_runs_at_the_start_of_each_preload(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    _post(client)
    _post(client)
    assert len(env.store.expired_calls) == 2


def test_delete_clears_only_the_tenant_cache(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    _post(client)
    count = len(env.store.data)
    env.tenant = TENANT_B
    _post(client)
    assert len(env.store.data) == 2 * count
    env.tenant = TENANT_A
    response = client.delete("/aoi-cache")
    assert response.status_code == 200 and response.json() == {"deleted": count}
    assert len(env.store.data) == count
    assert all(k.startswith(f"{TENANT_B}/") for k in env.store.data)
    assert client.delete("/aoi-cache").json() == {"deleted": 0}


def test_store_failure_is_503_without_path_or_cause(env: Env, client: TestClient) -> None:
    env.store.fail_delete = True
    response = client.delete("/aoi-cache")
    assert response.status_code == 503
    assert "/srv" not in response.text and "OSError" not in response.text


def test_unconfigured_cache_answers_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, env: Env
) -> None:
    app.dependency_overrides.pop(routes.get_aoi_cache_service)
    monkeypatch.setattr(routes, "_service", None)
    for name in (
        "GEO_MOSAIC_ROOT",
        "GEO_AOI_CACHE_SOURCES",
        "GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES",
    ):
        monkeypatch.delenv(name, raising=False)
    assert _post(client).status_code == 503
    assert _status(client, "x").status_code == 503
    assert client.delete("/aoi-cache").status_code == 503


def test_configuration_builds_service_from_env_and_derives_allowed_hosts(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, env: Env, tmp_path: Path
) -> None:
    app.dependency_overrides.pop(routes.get_aoi_cache_service)
    monkeypatch.setattr(routes, "_service", None)
    monkeypatch.setenv("GEO_MOSAIC_ROOT", str(tmp_path))
    monkeypatch.setenv(
        "GEO_AOI_CACHE_SOURCES", '{"osm": {"url_template": "' + REAL_TEMPLATE + '"}}'
    )
    monkeypatch.setenv("GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES", '["osm"]')
    service = routes.get_aoi_cache_service()
    assert service is routes.get_aoi_cache_service()
    assert client.delete("/aoi-cache").json() == {"deleted": 0}
    monkeypatch.setattr(routes, "_service", None)
    monkeypatch.setenv("GEO_AOI_CACHE_SOURCES", "not-json")
    assert client.delete("/aoi-cache").status_code == 503
    monkeypatch.setenv("GEO_AOI_CACHE_SOURCES", '{"osm": {"url_template": "http://x.example/{z}"}}')
    assert client.delete("/aoi-cache").status_code == 503
    monkeypatch.setattr(routes, "_service", None)
    routes.expire_on_startup()  # unconfigured/invalid cache is skipped silently


def test_openapi_documents_the_cache_routes() -> None:
    schema_document = app.openapi()
    published = Path(__file__).resolve().parents[3] / "openapi.json"
    assert schema_document == json.loads(published.read_text(encoding="utf-8"))
    paths = schema_document["paths"]
    create = paths["/projects/{project_id}/aoi-cache/preloads"]["post"]["responses"]
    assert {"202", "400", "401", "403", "422", "429", "503"} <= set(create)
    assert "get" in paths["/projects/{project_id}/aoi-cache/preloads/{preload_id}"]
    assert "delete" in paths["/aoi-cache"]
    schema = schema_document["components"]["schemas"]["PreloadRequestBody"]
    assert set(schema["properties"]) == {"source_id", "bbox", "zoom"}
    assert schema["additionalProperties"] is False


def test_responses_never_leak_credentials_paths_or_ips(env: Env, client: TestClient) -> None:
    env.service = env.build(owner=frozenset({"osm"}))
    texts = [_post(client).text, _post(client, {**BODY, "source_id": "x"}).text]
    texts.append(_status(client, "missing").text)
    texts.append(client.delete("/aoi-cache").text)
    for text in texts:
        assert SECRET not in text and "tiles.example.com" not in text
        assert "/tmp" not in text and "Traceback" not in text
