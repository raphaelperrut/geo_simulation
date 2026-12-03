"""GEO-0604 HTTP contract: read-only overlay tiles via index + object store (307 + ETag)."""

import ast
from dataclasses import replace
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0604_cortar_overlay_em_tiles_xyz as routes
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import (
    OverlayScope,
    TileEntry,
)
from contexts.raster.domain.geospatial_reference import (
    OverlayTileConflictError,
    OverlayTileStorageUnavailableError,
)
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectConflictError,
    ObjectNotFoundError,
    ObjectStoreError,
    StoredObjectInfo,
)

pytestmark = pytest.mark.contract_api

TENANT = UUID("01900000-0000-7000-8000-000000000001")
PROJECT = uuid4()
OVERLAY = uuid4()
SCOPE = OverlayScope(TENANT, "org", PROJECT)
SHA = "ab" * 32
URI = f"s3://tiles/{TENANT}/objects/{'c' * 32}"
SIGNED = "https://storage.example/signed?sig=abc"
ADDRESS = TileAddress(3, 4, 2)
URL = f"/projects/{PROJECT}/overlays/{OVERLAY}/tiles/3/4/2.png"


class IndexStub:
    def __init__(self) -> None:
        self.entries = {(SCOPE, OVERLAY, ADDRESS): TileEntry(ADDRESS, URI, SHA, 123)}
        self.down = False

    def lookup(self, scope: OverlayScope, overlay_id: UUID, address: TileAddress) -> Any:
        if self.down:
            raise OverlayTileStorageUnavailableError("index down")
        return self.entries.get((scope, overlay_id, address))

    def save_manifest(self, scope: OverlayScope, manifest: Any) -> None:
        raise AssertionError("the route is read-only")


class StoreStub:
    def __init__(self) -> None:
        self.info = StoredObjectInfo(URI.split("/", 3)[3], SHA, 123, "image/png", "m", "sse")
        self.head_error: Exception | None = None
        self.url_error: Exception | None = None
        self.heads: list[tuple[UUID, str]] = []
        self.urls: list[tuple[UUID, str, int]] = []

    def head(self, tenant_id: UUID, storage_uri: str) -> StoredObjectInfo:
        self.heads.append((tenant_id, storage_uri))
        if self.head_error is not None:
            raise self.head_error
        return self.info

    def get_signed_url(self, tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str:
        self.urls.append((tenant_id, storage_uri, ttl_seconds))
        if self.url_error is not None:
            raise self.url_error
        return SIGNED


@pytest.fixture
def index() -> IndexStub:
    return IndexStub()


@pytest.fixture
def store() -> StoreStub:
    return StoreStub()


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, index: IndexStub, store: StoreStub) -> TestClient:
    monkeypatch.setitem(app.dependency_overrides, routes.get_overlay_tile_index, lambda: index)
    monkeypatch.setitem(app.dependency_overrides, routes.get_tile_object_store, lambda: store)
    return TestClient(app, follow_redirects=False)


def _authenticate(monkeypatch: pytest.MonkeyPatch, scope: OverlayScope = SCOPE) -> None:
    async def tenant() -> str:
        return str(scope.tenant_id)

    async def principal() -> Principal:
        return Principal("principal", scope.organization_id)

    monkeypatch.setitem(app.dependency_overrides, get_tenant, tenant)
    monkeypatch.setitem(app.dependency_overrides, get_principal, principal)


def test_requires_server_authentication(client: TestClient) -> None:
    response = client.get(URL)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("prefix", ["", "/api/v1", "/v1"])
def test_tile_redirects_to_short_lived_signed_url_with_no_store_headers(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, prefix: str
) -> None:
    _authenticate(monkeypatch)
    response = client.get(prefix + URL)
    assert response.status_code == 307
    assert response.headers["location"] == SIGNED
    assert response.headers["etag"] == f'"{SHA}"'
    assert response.headers["cache-control"] == "private, no-store"
    assert response.content == b""
    assert store.heads[-1] == (TENANT, URI)
    assert store.urls[-1] == (TENANT, URI, 60)


@pytest.mark.parametrize("header", [f'"{SHA}"', f'W/"{SHA}"', "*", '"other"'])
def test_if_none_match_never_yields_304(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, header: str
) -> None:
    _authenticate(monkeypatch)
    response = client.get(URL, headers={"If-None-Match": header})
    assert response.status_code == 307
    assert response.headers["location"] == SIGNED
    assert response.headers["cache-control"] == "private, no-store"
    assert len(store.urls) == 1


def test_each_request_generates_a_fresh_signed_url(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub
) -> None:
    _authenticate(monkeypatch)
    urls = iter(["https://storage.example/signed?sig=1", "https://storage.example/signed?sig=2"])

    def sign(tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str:
        store.urls.append((tenant_id, storage_uri, ttl_seconds))
        return next(urls)

    monkeypatch.setattr(store, "get_signed_url", sign)
    first = client.get(URL)
    second = client.get(URL)
    assert (first.status_code, second.status_code) == (307, 307)
    assert first.headers["location"] != second.headers["location"]
    assert len(store.urls) == 2


def test_response_never_leaks_storage_uri(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _authenticate(monkeypatch)
    for response in (client.get(URL), client.get(URL.replace("/4/2", "/5/5"))):
        assert URI not in str(response.headers) + response.text


@pytest.mark.parametrize("boundary", ["omitted", "z", "project", "overlay", "tenant", "org"])
def test_missing_omitted_and_out_of_scope_tiles_have_identical_404s(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, boundary: str
) -> None:
    _authenticate(monkeypatch)
    reference = client.get(f"/projects/{PROJECT}/overlays/{uuid4()}/tiles/3/4/2.png")
    url = {
        "omitted": URL.replace("/4/2", "/5/5"),
        "z": URL.replace("/3/4/2", "/4/4/2"),
        "project": URL.replace(str(PROJECT), str(uuid4())),
        "overlay": URL.replace(str(OVERLAY), str(uuid4())),
    }.get(boundary, URL)
    if boundary == "tenant":
        _authenticate(monkeypatch, replace(SCOPE, tenant_id=UUID(int=7 << 76 | 1 << 64)))
    elif boundary == "org":
        _authenticate(monkeypatch, replace(SCOPE, organization_id="another"))
    response = client.get(url)
    assert reference.status_code == response.status_code == 404
    assert response.headers["content-type"] == reference.headers["content-type"]
    drop = {"correlation_id"}
    assert {k: v for k, v in response.json().items() if k not in drop} == {
        k: v for k, v in reference.json().items() if k not in drop
    }
    assert store.heads == [] and store.urls == []


def test_object_not_found_in_storage_is_404(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub
) -> None:
    _authenticate(monkeypatch)
    store.head_error = ObjectNotFoundError("gone")
    assert client.get(URL).status_code == 404
    assert store.urls == []


def test_invalid_index_storage_uri_is_404_before_head(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, index: IndexStub, store: StoreStub
) -> None:
    _authenticate(monkeypatch)
    for bad in (
        "s3://tiles/../x",
        f"s3://tiles/{uuid4()}/objects/{'c' * 32}",
        "file:///etc/passwd",
    ):
        index.entries[(SCOPE, OVERLAY, ADDRESS)] = TileEntry(ADDRESS, bad, SHA, 1)
        assert client.get(URL).status_code == 404
    assert store.heads == []


@pytest.mark.parametrize(
    "path",
    ["25/0/0", "3/8/0", "3/0/8", "3/-1/0", "3/0/-1", "-1/0/0", "0/1/0", "99999999999999999999/0/0"],
)
def test_invalid_tile_address_is_400(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, path: str
) -> None:
    _authenticate(monkeypatch)
    response = client.get(f"/projects/{PROJECT}/overlays/{OVERLAY}/tiles/{path}.png")
    assert response.status_code == 400
    assert store.heads == []


@pytest.mark.parametrize("path", ["a/0/0", "3/b/0", "3/0/c", "3/1.5/0", "3/0/0%2F..%2F1"])
def test_non_integer_coordinates_are_rejected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    _authenticate(monkeypatch)
    response = client.get(f"/projects/{PROJECT}/overlays/{OVERLAY}/tiles/{path}.png")
    assert response.status_code in {404, 422}


def test_malformed_ids_and_tenant_are_rejected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _authenticate(monkeypatch)
    assert client.get(f"/projects/x/overlays/{OVERLAY}/tiles/3/4/2.png").status_code == 422
    assert client.get(f"/projects/{PROJECT}/overlays/x/tiles/3/4/2.png").status_code == 422

    async def bad_tenant() -> str:
        return "not-a-uuid"

    monkeypatch.setitem(app.dependency_overrides, get_tenant, bad_tenant)
    assert client.get(URL).status_code == 404


def test_unconfigured_index_and_store_answer_503_without_fallback(
    monkeypatch: pytest.MonkeyPatch, store: StoreStub
) -> None:
    _authenticate(monkeypatch)
    bare = TestClient(app, follow_redirects=False)
    assert bare.get(URL).status_code == 503
    monkeypatch.setitem(app.dependency_overrides, routes.get_overlay_tile_index, IndexStub)
    assert bare.get(URL).status_code == 503  # index configured, store still missing
    monkeypatch.delitem(app.dependency_overrides, routes.get_overlay_tile_index)
    monkeypatch.setitem(app.dependency_overrides, routes.get_tile_object_store, lambda: store)
    assert bare.get(URL).status_code == 503  # store configured, index still missing
    assert store.heads == []


def test_index_unavailable_is_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, index: IndexStub
) -> None:
    _authenticate(monkeypatch)
    index.down = True
    assert client.get(URL).status_code == 503


@pytest.mark.parametrize("failing", ["head", "url"])
def test_storage_failures_are_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, failing: str
) -> None:
    _authenticate(monkeypatch)
    if failing == "head":
        store.head_error = ObjectStoreError("boom")
    else:
        store.url_error = ObjectStoreError("boom")
    response = client.get(URL)
    assert response.status_code == 503
    assert "boom" not in response.text and SIGNED not in response.text


@pytest.mark.parametrize(
    "info",
    [
        {"sha256": "cd" * 32},  # index and object disagree: never serve or cache
        {"media_type": "text/html"},
        {"sha256": ""},
    ],
)
def test_inconsistent_stored_object_is_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, store: StoreStub, info: dict[str, Any]
) -> None:
    _authenticate(monkeypatch)
    store.info = replace(store.info, **info)
    response = client.get(URL)
    assert response.status_code == 503
    assert "etag" not in response.headers and store.urls == []


def test_openapi_documents_the_tile_route() -> None:
    document = app.openapi()
    operation = document["paths"][
        "/v1/projects/{project_id}/overlays/{overlay_id}/tiles/{z}/{x}/{y}.png"
    ]["get"]
    assert {"307", "400", "401", "404", "422", "503"} <= set(operation["responses"])
    assert "304" not in operation["responses"]


def test_route_module_has_no_projection_or_storage_backend_imports() -> None:
    tree = ast.parse(Path(routes.__file__ or "").read_text("utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
    assert not {n for n in names if n.split(".")[0] in {"pyproj", "boto3", "numpy", "rasterio"}}
    assert "Transformer" not in names
    assert "contexts.storage.adapters" not in names


class _Failing:
    def __init__(self, error: Exception) -> None:
        self.error = error

    def put_staged(self, *args: Any, **kwargs: Any) -> Any:
        raise self.error

    def promote(self, *args: Any, **kwargs: Any) -> Any:
        raise self.error


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (IntegrityError("x"), OverlayTileConflictError),
        (ObjectConflictError("x"), OverlayTileConflictError),
        (ObjectStoreError("x"), OverlayTileStorageUnavailableError),
        (ObjectNotFoundError("x"), OverlayTileStorageUnavailableError),
    ],
)
def test_write_adapter_translates_storage_errors_in_one_place(
    error: Exception, expected: type[Exception]
) -> None:
    writer = routes.ObjectStoreTileWriter(_Failing(error))  # type: ignore[arg-type]
    with pytest.raises(expected):
        writer.put_staged(TENANT, b"png", idempotency_key="k")
    with pytest.raises(expected):
        writer.promote(object(), expected_sha256=SHA)
