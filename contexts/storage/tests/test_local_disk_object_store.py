"""GEO-0903: local-disk object store; mirrors test_s3_adapter scenarios plus filesystem safety."""

import io
import os
import stat
import zipfile
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits, sha256_hex
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectConflictError,
    ObjectNotFoundError,
    ObjectStoreError,
    QuarantineRejectedError,
)
from contexts.storage.domain.artifact import Artifact  # noqa: F401  (URI regex coherence)
from contexts.storage.domain.object_key_policy import (
    InvalidObjectKeyError,
    new_object_key,
    parse_uri,
)

T1 = UUID("0192f3a0-0000-7000-8000-000000000001")
T2 = UUID("0192f3a0-0000-7000-8000-000000000002")
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
LIMITS = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}))


def store(root: Path, limits: StorageLimits = LIMITS, **kw: Any) -> LocalDiskObjectStore:
    return LocalDiskObjectStore(root, limits, **kw)


def stage(s: LocalDiskObjectStore, tenant: UUID = T1, **kw: Any) -> Any:
    args: dict[str, Any] = {
        "declared_media_type": "image/png",
        "classification": "SENSITIVE",
        "metadata": {"producer": "geo"},
    }
    args.update(kw)
    return s.put_staged(tenant, PNG, **args)


def files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*") if p.is_file()]


def test_stage_promote_head_delete(tmp_path: Path) -> None:
    s = store(tmp_path)
    staged = stage(s)
    assert staged.sha256 == sha256_hex(PNG)
    staging_file = tmp_path / staged.key
    assert staging_file.read_bytes() == PNG
    uri = s.promote(staged, expected_sha256=staged.sha256)
    assert uri.startswith("artifact://")
    assert not staging_file.exists()  # quarantine copy removed
    info = s.head(T1, uri)
    assert info.sha256 == staged.sha256 and info.size_bytes == len(PNG)
    assert info.media_type == "image/png" and info.metadata_hash == staged.metadata_hash
    s.delete(T1, uri)
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, uri)
    s.delete(T1, uri)  # idempotent, like S3
    assert files(tmp_path) == []


def test_signed_url_not_supported(tmp_path: Path) -> None:
    s = store(tmp_path)
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    with pytest.raises(ObjectStoreError, match="not supported"):
        s.get_signed_url(T1, uri, 300)


def test_other_tenant_cannot_access(tmp_path: Path) -> None:
    s = store(tmp_path)
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    with pytest.raises(ObjectNotFoundError):
        s.head(T2, uri)
    with pytest.raises(ObjectNotFoundError):
        s.head(T2, "artifact://local-artifacts/garbage")
    with pytest.raises(ObjectNotFoundError):
        s.delete(T2, uri)
    assert s.head(T1, uri).sha256 == sha256_hex(PNG)


def test_tenant_isolation_on_disk(tmp_path: Path) -> None:
    s = store(tmp_path)
    a, b = stage(s, T1), stage(s, T2)
    ua = s.promote(a, expected_sha256=a.sha256)
    ub = s.promote(b, expected_sha256=b.sha256)
    assert {p.name for p in tmp_path.iterdir()} == {str(T1), str(T2)}
    assert all(str(T1) in str(p) for p in files(tmp_path / str(T1)))
    assert s.head(T1, ua).key != s.head(T2, ub).key
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, ub)


def test_integrity_and_quarantine_rules(tmp_path: Path) -> None:
    s = store(tmp_path)
    with pytest.raises(IntegrityError):
        stage(s, client_sha256="0" * 64)
    with pytest.raises(QuarantineRejectedError):
        stage(s, declared_media_type="application/pdf")
    with pytest.raises(QuarantineRejectedError):
        store(tmp_path, StorageLimits({}, 4, frozenset({"image/png"}))).put_staged(
            T1, PNG, declared_media_type="image/png", classification="PUBLIC", metadata={}
        )
    with pytest.raises(ObjectStoreError):
        stage(s, classification="BOGUS")
    assert files(tmp_path) == []  # rejected content is never persisted
    staged = stage(s)
    with pytest.raises(IntegrityError):
        s.promote(staged, expected_sha256="1" * 64)


def test_text_artifacts_zip_bomb_and_scanner(tmp_path: Path) -> None:
    lim = StorageLimits({}, 10**6, frozenset({"application/json", "application/zip"}))
    s = store(tmp_path, lim)
    kw: dict[str, Any] = {"classification": "INTERNAL", "metadata": {}}
    assert s.put_staged(T1, b'{"a": 1}', declared_media_type="application/json", **kw)
    with pytest.raises(QuarantineRejectedError):
        s.put_staged(T1, b"{bad", declared_media_type="application/json", **kw)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("a.txt", b"0" * 10_000_000)
    with pytest.raises(QuarantineRejectedError):
        s.put_staged(T1, buf.getvalue(), declared_media_type="application/zip", **kw)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../evil", b"x")
    with pytest.raises(QuarantineRejectedError):
        s.put_staged(T1, buf.getvalue(), declared_media_type="application/zip", **kw)
    scan = store(tmp_path / "scan", lim, malware_scanner=lambda _: False)
    with pytest.raises(QuarantineRejectedError):
        scan.put_staged(T1, b"{}", declared_media_type="application/json", **kw)


def test_tenant_limit_override(tmp_path: Path) -> None:
    lim = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}), {T1: 4})
    with pytest.raises(QuarantineRejectedError):
        stage(store(tmp_path, lim))


def test_idempotency_key(tmp_path: Path) -> None:
    s = store(tmp_path)
    assert stage(s, idempotency_key="k1") == stage(s, idempotency_key="k1")
    assert len(files(tmp_path)) == 2  # data + sidecar, written once
    with pytest.raises(IntegrityError):
        s.put_staged(
            T1,
            PNG + b"x",
            declared_media_type="image/png",
            classification="SENSITIVE",
            metadata={},
            idempotency_key="k1",
        )


def test_promote_conflict_and_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    s = store(tmp_path)
    staged = stage(s)
    uri = s.promote(staged, expected_sha256=staged.sha256)
    with pytest.raises(ObjectNotFoundError):  # staging already consumed
        s.promote(staged, expected_sha256=staged.sha256)
    # Forced collision on the final key: compare-and-set must refuse and keep staging.
    again = stage(s)
    existing = parse_uri(uri, T1)[2]
    monkeypatch.setattr(
        "contexts.storage.adapters.local_disk_object_store.promoted_key",
        lambda *_: existing,
    )
    with pytest.raises(ObjectConflictError):
        s.promote(again, expected_sha256=again.sha256)
    assert (tmp_path / again.key).exists()
    assert s.head(T1, uri).sha256 == sha256_hex(PNG)
    assert not [p for p in files(tmp_path) if p.name.startswith(".tmp-")]


def test_promote_detects_tampered_staging(tmp_path: Path) -> None:
    s = store(tmp_path)
    staged = stage(s)
    path = tmp_path / staged.key
    path.write_bytes(PNG + b"tampered")
    with pytest.raises(IntegrityError):
        s.promote(staged, expected_sha256=staged.sha256)
    assert path.exists()
    assert not files(tmp_path / str(T1) / "objects")


def test_promoted_object_is_immutable_and_unique(tmp_path: Path) -> None:
    s = store(tmp_path)
    a, b = stage(s), stage(s)
    ua = s.promote(a, expected_sha256=a.sha256)
    ub = s.promote(b, expected_sha256=b.sha256)
    assert ua != ub  # a new version always gets a distinct key
    obj = tmp_path / parse_uri(ua, T1)[2]
    assert stat.S_IMODE(obj.stat().st_mode) == 0o600
    with pytest.raises(FileExistsError):  # exclusive creation: no overwrite path
        os.close(os.open(obj, os.O_WRONLY | os.O_CREAT | os.O_EXCL))
    assert obj.read_bytes() == PNG


def test_permissions_0700_0600(tmp_path: Path) -> None:
    root = tmp_path / "root"
    s = store(root)
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    assert uri
    for p in [root, *root.rglob("*")]:
        mode = stat.S_IMODE(p.stat().st_mode)
        assert mode == (0o700 if p.is_dir() else 0o600), p


def test_symlinked_components_refused(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    root = tmp_path / "root"
    root.mkdir()
    s = store(root)
    (root / str(T1)).symlink_to(outside, target_is_directory=True)  # tenant dir is a symlink
    with pytest.raises(ObjectStoreError):
        stage(s)
    assert list(outside.iterdir()) == []
    (root / str(T1)).unlink()
    (root / str(T1)).mkdir()
    (root / str(T1) / "staging").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ObjectStoreError):
        stage(s)
    assert list(outside.iterdir()) == []


def test_symlinked_object_file_refused(tmp_path: Path) -> None:
    s = store(tmp_path)
    secret = tmp_path / "secret.bin"
    secret.write_bytes(PNG)
    staged = stage(s)
    path = tmp_path / staged.key
    path.unlink()
    path.symlink_to(secret)
    with pytest.raises(ObjectStoreError):
        s.promote(staged, expected_sha256=staged.sha256)
    assert secret.read_bytes() == PNG


def test_symlinked_root_refused(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(ObjectStoreError):
        stage(store(link))
    assert list(real.iterdir()) == []


@pytest.mark.parametrize(
    "bad",
    [
        f"{T1}/staging/../../x",
        f"{T1}/objects/{'a' * 31}/",
        f"{T1}//objects/{'a' * 32}",
        f"../{T1}/objects/{'a' * 32}",
        f"{T1}/objects/{'a' * 32}.meta",
        f"{T1}/objects/{'a' * 32}/../{'b' * 32}",
    ],
)
def test_malicious_key_cannot_escape_root(tmp_path: Path, bad: str) -> None:
    root = tmp_path / "root"
    s = store(root)
    stage(s)
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, f"artifact://local-artifacts/{bad}")
    with pytest.raises(ObjectNotFoundError):
        s.delete(T1, f"artifact://local-artifacts/{bad}")
    from contexts.storage.application.ports import StagedObject

    forged = StagedObject(T1, bad, sha256_hex(PNG), len(PNG), "image/png", "x", "PUBLIC")
    with pytest.raises(InvalidObjectKeyError):
        s.promote(forged, expected_sha256=forged.sha256)
    assert all(root in p.parents for p in files(tmp_path))


def test_foreign_scheme_and_bucket_rejected(tmp_path: Path) -> None:
    s = store(tmp_path)
    key = new_object_key(T1, "objects")
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, f"s3://local-artifacts/{key}")
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, f"artifact://other-bucket/{key}")
    with pytest.raises(InvalidObjectKeyError):
        store(tmp_path, bucket="X")


def test_temporary_removed_on_write_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    s = store(tmp_path)

    def boom(*_: Any, **__: Any) -> None:
        raise OSError("disk full")

    monkeypatch.setattr("contexts.storage.adapters.local_disk_object_store.os.fsync", boom)
    with pytest.raises(ObjectStoreError):
        stage(s)
    assert files(tmp_path) == []
