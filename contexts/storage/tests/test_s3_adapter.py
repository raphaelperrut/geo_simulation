"""FOUND-0025: key policy, port adapter with an in-memory fake client, optional MinIO."""

import os
from typing import Any
from uuid import UUID

import pytest

from contexts.storage.adapters.s3_adapter import S3ObjectStore, StorageLimits, sha256_hex
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectNotFoundError,
    ObjectStoreError,
    QuarantineRejectedError,
)
from contexts.storage.domain.artifact import Artifact  # noqa: F401  (URI regex coherence)
from contexts.storage.domain.object_key_policy import (
    InvalidObjectKeyError,
    build_uri,
    new_object_key,
    parse_uri,
    sanitize_metadata,
    validate_object_key,
)

T1 = UUID("0192f3a0-0000-7000-8000-000000000001")
T2 = UUID("0192f3a0-0000-7000-8000-000000000002")
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
LIMITS = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}))


class _NotFound(Exception):
    response = {"Error": {"Code": "404"}}


class FakeS3:
    def __init__(self) -> None:
        self.objects: dict[str, dict[str, Any]] = {}

    def put_object(self, **kw: Any) -> None:
        if kw["Key"] in self.objects:
            raise ObjectStoreError("exists")
        self.objects[kw["Key"]] = kw

    def head_object(self, Bucket: str, Key: str) -> dict[str, Any]:  # noqa: N803
        if Key not in self.objects:
            raise _NotFound()
        o = self.objects[Key]
        return {
            "Metadata": o["Metadata"],
            "ContentLength": len(o["Body"]),
            "ContentType": o["ContentType"],
            "ServerSideEncryption": o["ServerSideEncryption"],
        }

    def copy_object(self, Bucket: str, Key: str, CopySource: dict[str, str], **kw: Any) -> None:  # noqa: N803
        if Key in self.objects:
            raise ObjectStoreError("exists")
        # Like S3: the copy only keeps the SSE explicitly requested, not the source's.
        self.objects[Key] = {
            **self.objects[CopySource["Key"]],
            "ServerSideEncryption": kw.get("ServerSideEncryption", "bucket-default"),
            "SSEKMSKeyId": kw.get("SSEKMSKeyId"),
        }

    def delete_object(self, Bucket: str, Key: str) -> None:  # noqa: N803
        self.objects.pop(Key, None)

    def generate_presigned_url(self, op: str, Params: dict[str, str], ExpiresIn: int) -> str:  # noqa: N803
        return f"https://signed.local/{Params['Key']}?e={ExpiresIn}"


def store(client: Any = None) -> S3ObjectStore:
    return S3ObjectStore(client or FakeS3(), "bucket-a", LIMITS)


def stage(s: S3ObjectStore, **kw: Any) -> Any:
    args: dict[str, Any] = {
        "declared_media_type": "image/png",
        "classification": "SENSITIVE",
        "metadata": {"producer": "geo"},
    }
    args.update(kw)
    return s.put_staged(T1, PNG, **args)


def test_keys_are_tenant_scoped_opaque_and_unique() -> None:
    a, b = new_object_key(T1), new_object_key(T1)
    assert a != b and a.startswith(f"{T1}/staging/")
    assert validate_object_key(a, T1) == a


@pytest.mark.parametrize(
    "bad",
    [
        f"{T1}/staging/../{'a' * 32}",
        f"{T1}//staging/{'a' * 32}",
        f"{T1}/staging/{'A' * 32}",
        f"{T1}/staging/name.png",
        "../x",
    ],
)
def test_invalid_keys_rejected(bad: str) -> None:
    with pytest.raises(InvalidObjectKeyError):
        validate_object_key(bad, T1)


def test_cross_tenant_key_rejected() -> None:
    with pytest.raises(InvalidObjectKeyError):
        validate_object_key(new_object_key(T2), T1)
    with pytest.raises(InvalidObjectKeyError):
        parse_uri(build_uri("s3", "bucket-a", new_object_key(T2)), T1)


def test_uri_matches_artifact_contract_regex() -> None:
    assert build_uri("minio", "bucket-a", new_object_key(T1)).startswith("minio://")
    with pytest.raises(InvalidObjectKeyError):
        build_uri("http", "bucket-a", new_object_key(T1))


def test_metadata_whitelist() -> None:
    assert sanitize_metadata({"producer": "x"}, frozenset({"producer"})) == {"producer": "x"}
    with pytest.raises(InvalidObjectKeyError):
        sanitize_metadata({"evil": "x"}, frozenset({"producer"}))
    with pytest.raises(InvalidObjectKeyError):
        sanitize_metadata({"producer": "a\nb"}, frozenset({"producer"}))


def test_stage_promote_head_sign_delete() -> None:
    client = FakeS3()
    s = store(client)
    staged = stage(s)
    assert staged.sha256 == sha256_hex(PNG)
    uri = s.promote(staged, expected_sha256=staged.sha256)
    assert staged.key not in client.objects  # quarantine copy removed
    info = s.head(T1, uri)
    assert info.sha256 == staged.sha256 and info.encryption_profile == "aws:kms"
    assert info.metadata_hash == staged.metadata_hash
    assert "e=300" in s.get_signed_url(T1, uri, 300)
    s.delete(T1, uri)
    with pytest.raises(ObjectNotFoundError):
        s.head(T1, uri)


def test_other_tenant_cannot_access() -> None:
    s = store()
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    with pytest.raises(ObjectNotFoundError):
        s.head(T2, uri)
    with pytest.raises(ObjectNotFoundError):
        s.head(T2, "s3://bucket-a/garbage")


def test_integrity_and_quarantine_rules() -> None:
    s = store()
    with pytest.raises(IntegrityError):
        stage(s, client_sha256="0" * 64)
    with pytest.raises(QuarantineRejectedError):
        stage(s, declared_media_type="application/pdf")
    with pytest.raises(QuarantineRejectedError):
        S3ObjectStore(
            FakeS3(), "bucket-a", StorageLimits({}, 4, frozenset({"image/png"}))
        ).put_staged(T1, PNG, declared_media_type="image/png", classification="PUBLIC", metadata={})
    staged = stage(s)
    with pytest.raises(IntegrityError):
        s.promote(staged, expected_sha256="1" * 64)


def test_promoted_object_keeps_classification_sse() -> None:
    client = FakeS3()
    s = S3ObjectStore(client, "bucket-a", LIMITS, kms_key_id="kms-1")
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    assert s.head(T1, uri).encryption_profile == "aws:kms"
    assert client.objects[parse_uri(uri, T1)[2]]["SSEKMSKeyId"] == "kms-1"


def test_text_artifacts_and_zip_bomb_and_scanner() -> None:
    import io
    import zipfile

    lim = StorageLimits({}, 10**6, frozenset({"application/json", "application/zip"}))
    s = S3ObjectStore(FakeS3(), "bucket-a", lim)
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
    scan = S3ObjectStore(FakeS3(), "bucket-a", lim, malware_scanner=lambda _: False)
    with pytest.raises(QuarantineRejectedError):
        scan.put_staged(T1, b"{}", declared_media_type="application/json", **kw)


def test_tenant_limit_override() -> None:
    lim = StorageLimits({"image/png": 1024}, 512, frozenset({"image/png"}), {T1: 4})
    with pytest.raises(QuarantineRejectedError):
        stage(S3ObjectStore(FakeS3(), "bucket-a", lim))


def test_idempotency_key_and_ttl_cap() -> None:
    client = FakeS3()
    s = store(client)
    assert stage(s, idempotency_key="k1") == stage(s, idempotency_key="k1")
    assert len(client.objects) == 1
    with pytest.raises(IntegrityError):
        s.put_staged(
            T1,
            PNG + b"x",
            declared_media_type="image/png",
            classification="SENSITIVE",
            metadata={},
            idempotency_key="k1",
        )
    uri = s.promote(stage(s), expected_sha256=sha256_hex(PNG))
    with pytest.raises(ObjectStoreError):
        s.get_signed_url(T1, uri, 86400)


@pytest.mark.skipif(not os.environ.get("MINIO_TEST_ENDPOINT"), reason="MinIO not configured")
def test_minio_integration() -> None:  # pragma: no cover - needs a running MinIO + boto3
    import boto3  # type: ignore[import-not-found,unused-ignore]

    client = boto3.client(
        "s3",
        endpoint_url=os.environ["MINIO_TEST_ENDPOINT"],
        aws_access_key_id=os.environ["MINIO_TEST_ACCESS_KEY"],
        aws_secret_access_key=os.environ["MINIO_TEST_SECRET_KEY"],
    )
    s = S3ObjectStore(client, os.environ["MINIO_TEST_BUCKET"], LIMITS, scheme="minio")
    staged = stage(s, classification="PUBLIC")
    uri = s.promote(staged, expected_sha256=staged.sha256)
    assert s.head(T1, uri).sha256 == staged.sha256
    s.delete(T1, uri)
