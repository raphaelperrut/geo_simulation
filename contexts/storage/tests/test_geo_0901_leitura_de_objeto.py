"""GEO-0901 (lote 5e-2): ``LocalDiskObjectStore.read_object`` is bounded and integrity-checked."""

import os
from pathlib import Path
from uuid import UUID

import pytest

from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0901_leitura_de_objeto import (
    ObjectReadPort,
    ObjectTooLargeError,
)
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectNotFoundError,
    ObjectStoreError,
)

T1 = UUID("0192f3a0-0000-7000-8000-000000000001")
T2 = UUID("0192f3a0-0000-7000-8000-000000000002")
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
LIMITS = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}))


def put(root: Path, tenant: UUID = T1) -> tuple[LocalDiskObjectStore, str, Path]:
    store = LocalDiskObjectStore(root, LIMITS)
    staged = store.put_staged(
        tenant,
        PNG,
        declared_media_type="image/png",
        classification="SENSITIVE",
        metadata={"producer": "geo"},
    )
    uri = store.promote(staged, expected_sha256=staged.sha256)
    return store, uri, root / uri.split("//", 1)[1].split("/", 1)[1]


def test_store_satisfies_the_read_port(tmp_path: Path) -> None:
    store, _, _ = put(tmp_path)
    port: ObjectReadPort = store
    assert port is store


def test_intact_object_is_returned(tmp_path: Path) -> None:
    store, uri, _ = put(tmp_path)
    assert store.read_object(T1, uri, len(PNG)) == PNG


def test_tampered_object_is_an_integrity_error(tmp_path: Path) -> None:
    store, uri, path = put(tmp_path)
    path.write_bytes(PNG[:-1] + b"1")
    with pytest.raises(IntegrityError):
        store.read_object(T1, uri, len(PNG))


def test_swapped_symlink_is_refused(tmp_path: Path) -> None:
    store, uri, path = put(tmp_path)
    outside = tmp_path / "outside.bin"
    outside.write_bytes(PNG)
    path.unlink()
    os.symlink(outside, path)
    with pytest.raises(ObjectStoreError) as caught:
        store.read_object(T1, uri, len(PNG))
    assert not isinstance(caught.value, ObjectNotFoundError)


def test_symlinked_tenant_directory_is_refused(tmp_path: Path) -> None:
    store, uri, _ = put(tmp_path)
    moved = tmp_path / "moved"
    (tmp_path / str(T1)).rename(moved)
    os.symlink(moved, tmp_path / str(T1))
    with pytest.raises(ObjectStoreError):
        store.read_object(T1, uri, len(PNG))


def test_other_tenant_cannot_read(tmp_path: Path) -> None:
    store, uri, _ = put(tmp_path)
    with pytest.raises(ObjectNotFoundError):
        store.read_object(T2, uri, len(PNG))


def test_object_above_the_limit_is_refused(tmp_path: Path) -> None:
    store, uri, path = put(tmp_path)
    with pytest.raises(ObjectTooLargeError):
        store.read_object(T1, uri, len(PNG) - 1)
    # Growth after the sidecar was written is also caught, with a typed error.
    path.write_bytes(PNG + b"x")
    with pytest.raises(ObjectTooLargeError):
        store.read_object(T1, uri, len(PNG))


def test_missing_object_is_not_found(tmp_path: Path) -> None:
    store, uri, path = put(tmp_path)
    path.unlink()
    with pytest.raises(ObjectNotFoundError):
        store.read_object(T1, uri, len(PNG))
    other = LocalDiskObjectStore(tmp_path / "empty", LIMITS)
    with pytest.raises(ObjectNotFoundError):
        other.read_object(T1, uri, len(PNG))
