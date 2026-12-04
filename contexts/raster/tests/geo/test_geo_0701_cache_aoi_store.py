"""GEO-0701 lote 4c: disk cache integration tests with an injected clock."""

import hashlib
import os
import stat
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0701_cache_aoi import (
    CacheDecision,
    expire_idle_entries,
    plan_aoi_tiles,
    preload_aoi,
    touch_aoi,
)
from contexts.raster.domain.geo_0701_cache_aoi import AoiRequest, InvalidAoiError, make_cache_key

pytestmark = pytest.mark.geo

T0 = datetime(2026, 1, 1, tzinfo=UTC)
KEY = "tenant/project/source/5/3/4"
TEMPLATE = "https://tiles.example/{z}/{x}/{y}"


@dataclass
class AoiDiskClock:
    current: datetime = T0

    def now(self) -> datetime:
        return self.current

    def sleep(self, seconds: float) -> None:
        self.current += timedelta(seconds=seconds)


def _path(root: Path, key: str) -> Path:
    digest = hashlib.sha256(key.encode()).hexdigest()
    return root / key.split("/", 1)[0] / "aoi-cache" / digest[:2] / digest[2:4] / digest


def test_put_get_delete_and_permissions(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    assert store.get_tile(KEY) is None
    store.put_tile(KEY, b"tile")
    assert DiskTileCacheStore(tmp_path, clock).get_tile(KEY) == b"tile"
    path = _path(tmp_path, KEY)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    for directory in path.parents:
        if directory == tmp_path:
            break
        assert stat.S_IMODE(directory.stat().st_mode) == 0o700
    store.delete(KEY)
    store.delete(KEY)
    assert not path.exists()


def test_immutable_tile(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    store.put_tile(KEY, b"tile")
    path = _path(tmp_path, KEY)
    before = path.stat()
    clock.current += timedelta(hours=1)
    store.put_tile(KEY, b"tile")
    with pytest.raises(FileExistsError, match="immutable"):
        store.put_tile(KEY, b"other")
    assert store.get_tile(KEY) == b"tile"
    assert path.stat().st_ino == before.st_ino
    assert path.stat().st_mtime_ns == before.st_mtime_ns
    assert list(path.parent.iterdir()) == [path]


@pytest.mark.parametrize("kind", ["missing", "file", "symlink", "symlink_ancestor"])
def test_invalid_root(tmp_path: Path, kind: str) -> None:
    root = tmp_path / "root"
    if kind == "file":
        root.touch()
    elif kind.startswith("symlink"):
        target = tmp_path / "target"
        target.mkdir()
        (target / "child").mkdir()
        root.symlink_to(target, target_is_directory=True)
        if kind == "symlink_ancestor":
            root = root / "child"
    with pytest.raises(ValueError, match="GEO_MOSAIC_ROOT"):
        DiskTileCacheStore(root, AoiDiskClock())


@pytest.mark.parametrize("index", [0, 1, 2, 3, 4])
def test_symlink_component_refused(tmp_path: Path, index: int) -> None:
    store = DiskTileCacheStore(tmp_path, AoiDiskClock())
    outside = tmp_path / ".outside"
    outside.mkdir()
    target = outside if index < 4 else outside / "tile"
    if index == 4:
        target.write_bytes(b"untouched")
    path = _path(tmp_path, KEY)
    component = tmp_path.joinpath(*path.relative_to(tmp_path).parts[: index + 1])
    component.parent.mkdir(parents=True, exist_ok=True)
    component.symlink_to(target, target_is_directory=index < 4)
    for operation in (store.get_tile, store.delete):
        with pytest.raises(OSError):
            operation(KEY)
    with pytest.raises(OSError):
        store.put_tile(KEY, b"tile")
    if index == 4:
        assert target.read_bytes() == b"untouched"
    else:
        assert not list(outside.iterdir())


def test_hostile_key_is_hashed_and_tenant_is_validated(tmp_path: Path) -> None:
    store = DiskTileCacheStore(tmp_path, AoiDiskClock())
    hostile = "tenant/../../outside/\x00/file"
    store.put_tile(hostile, b"tile")
    assert store.get_tile(hostile) == b"tile"
    assert _path(tmp_path, hostile).is_file()
    assert {path.name for path in tmp_path.iterdir()} == {"tenant"}
    with pytest.raises(InvalidAoiError, match="tenant"):
        store.put_tile("../outside", b"tile")
    with pytest.raises(InvalidAoiError, match="tenant"):
        store.delete_tenant("../outside")


def test_failed_publication_cleans_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = DiskTileCacheStore(tmp_path, AoiDiskClock())
    path = _path(tmp_path, KEY)

    def fail_link(*args: object, **kwargs: object) -> None:
        assert not path.exists()
        assert len(list(path.parent.glob(".tile-*"))) == 1
        raise OSError("simulated link failure")

    monkeypatch.setattr(os, "link", fail_link)
    with pytest.raises(OSError, match="simulated"):
        store.put_tile(KEY, b"tile")
    assert list(path.parent.iterdir()) == []
    assert store.get_tile(KEY) is None


def test_sha_mismatch_removes_entry(tmp_path: Path) -> None:
    store = DiskTileCacheStore(tmp_path, AoiDiskClock())
    store.put_tile(KEY, b"tile")
    path = _path(tmp_path, KEY)
    header, _ = path.read_bytes().split(b"\n", 1)
    path.write_bytes(header + b"\ncorrupted")
    assert store.get_tile(KEY) is None
    assert not path.exists()


@pytest.mark.parametrize("invalid_header", [False, True], ids=["payload", "header"])
def test_put_replaces_corrupt_entry(tmp_path: Path, invalid_header: bool) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    store.put_tile(KEY, b"old")
    path = _path(tmp_path, KEY)
    header, _ = path.read_bytes().split(b"\n", 1)
    path.write_bytes((b"invalid" if invalid_header else header) + b"\ncorrupted")
    clock.current += timedelta(days=1)

    stores = [DiskTileCacheStore(tmp_path, clock) for _ in range(4)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda worker: worker.put_tile(KEY, b"new"), stores))

    assert store.get_tile(KEY) == b"new"
    assert list(path.parent.iterdir()) == [path]
    assert store.list_expired(clock.now() + timedelta(days=14)) == ()
    assert store.list_expired(clock.now() + timedelta(days=15)) == (KEY,)


def test_idle_expiry_boundary(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    store.put_tile(KEY, b"tile")
    other = KEY + "/other"
    store.put_tile(other, b"tile")
    clock.current = T0 + timedelta(days=14, hours=23)
    assert store.list_expired(clock.now()) == ()
    assert store.get_tile(KEY) == b"tile"
    clock.current = T0 + timedelta(days=15)
    assert store.get_tile(other) is None
    assert store.list_expired(clock.now()) == (KEY,)
    assert expire_idle_entries(clock.now(), store) == 1
    assert store.get_tile(KEY) is None


def test_touch_aoi_renews_all_tiles(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    request = AoiRequest("tenant", "project", "source", (-10.0, -10.0, 10.0, 10.0), 2)
    keys = tuple(
        make_cache_key(request.tenant, request.project, request.source_id, 2, address, TEMPLATE)
        for address in plan_aoi_tiles(request).tiles
    )
    assert len(keys) > 1
    for key in (*keys, KEY):
        store.put_tile(key, b"tile")
    clock.current += timedelta(days=14)
    touch_aoi(request, TEMPLATE + "?token=ignored", store, clock)
    clock.current += timedelta(days=1)
    assert store.list_expired(clock.now()) == (KEY,)
    clock.current += timedelta(days=14)
    assert set(store.list_expired(clock.now())) == {*keys, KEY}


def test_delete_tenant_is_scoped_and_symlink_safe(tmp_path: Path) -> None:
    store = DiskTileCacheStore(tmp_path, AoiDiskClock())
    other = "other/project/source/5/3/4"
    for key in (KEY, KEY + "/extra", other):
        store.put_tile(key, b"tile")
    sibling = tmp_path / "tenant" / "mosaic.tif"
    sibling.write_bytes(b"mosaic")
    cache = tmp_path / "tenant" / "aoi-cache"
    (cache / "ff").symlink_to(tmp_path / "other", target_is_directory=True)
    assert store.delete_tenant("tenant") == 2
    assert store.delete_tenant("tenant") == 0
    assert not cache.exists()
    assert sibling.read_bytes() == b"mosaic"
    assert store.get_tile(other) == b"tile"
    cache.symlink_to(tmp_path / "other", target_is_directory=True)
    with pytest.raises(OSError):
        store.delete_tenant("tenant")
    assert store.get_tile(other) == b"tile"


def test_concurrent_put_same_key(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    # Separate instances exercise the no-overwrite publication as well as shared workers.
    stores = [DiskTileCacheStore(tmp_path, clock) for _ in range(4)]

    def write(index: int) -> None:
        stores[index % len(stores)].put_tile(KEY, b"tile" * 1024)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(write, range(16)))
    path = _path(tmp_path, KEY)
    assert stores[0].get_tile(KEY) == b"tile" * 1024
    assert list(path.parent.iterdir()) == [path]


def test_template_changes_invalidate_preload_keys(tmp_path: Path) -> None:
    clock = AoiDiskClock()
    store = DiskTileCacheStore(tmp_path, clock)
    request = AoiRequest("tenant", "project", "source", (1.0, 1.0, 2.0, 2.0), 2)

    class Fetcher:
        calls = 0

        def fetch_tile(self, address: TileAddress) -> bytes:
            self.calls += 1
            return str(self.calls).encode()

    fetcher = Fetcher()

    def preload(template: str) -> str:
        result = preload_aoi(
            request,
            fetcher=fetcher,
            store=store,
            clock=clock,
            sleeper=clock,
            url_template=template,
            decision=CacheDecision(True, None, None, False),
        )
        return next(iter(result.manifest.tile_sha256.values()))

    original = preload(TEMPLATE + "?token=first")
    assert preload(TEMPLATE + "?token=second") == original
    assert fetcher.calls == 1
    new_template = TEMPLATE + "?style=other"
    assert preload(new_template) != original
    assert fetcher.calls == 2
    (address,) = plan_aoi_tiles(request).tiles
    old_key = make_cache_key("tenant", "project", "source", 2, address, TEMPLATE)
    assert store.get_tile(old_key) == b"1"
    new_key = make_cache_key("tenant", "project", "source", 2, address, new_template)
    assert store.get_tile(new_key) == b"2"
