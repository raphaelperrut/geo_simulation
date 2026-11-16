"""FOUND-0025: S3/MinIO adapter, the only place that talks to the S3 SDK client.

The boto3-compatible ``client`` is injected (no env, no globals, no static credentials here);
SDK errors are translated into the domain errors of ``application.ports``.
"""

import hashlib
import io
import json
import zipfile
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from contexts.storage.application.ports import (
    IntegrityError,
    ObjectConflictError,
    ObjectNotFoundError,
    ObjectStoreError,
    QuarantineRejectedError,
    StagedObject,
    StoredObjectInfo,
)
from contexts.storage.domain.object_key_policy import (
    InvalidObjectKeyError,
    build_uri,
    new_object_key,
    parse_uri,
    promoted_key,
    sanitize_metadata,
    validate_object_key,
)

# Magic-byte sniffing, never the file extension.
MAGIC: tuple[tuple[bytes, str], ...] = (
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"%PDF-", "application/pdf"),
    (b"II*\x00", "image/tiff"),
    (b"MM\x00*", "image/tiff"),
    (b"PK\x03\x04", "application/zip"),
)
SSE_BY_CLASSIFICATION = {
    "PUBLIC": "AES256",
    "INTERNAL": "AES256",
    "SENSITIVE": "aws:kms",
    "RESTRICTED": "aws:kms",
}
METADATA_KEYS = frozenset({"artifact-type", "producer", "schema-version"})


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def metadata_hash(metadata: dict[str, str]) -> str:
    return sha256_hex(json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode())


TEXT_TYPES = frozenset({"application/json", "text/csv", "text/plain"})


def _is_text(data: bytes, media_type: str) -> bool:
    """Structural check for text artifacts (REPORT/AUDIT/PLAN/PROMPT/LOG): strict UTF-8, no NUL."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    if "\x00" in text:
        return False
    if media_type == "application/json":
        try:
            json.loads(text)
        except ValueError:
            return False
    return True


def sniff_media_type(data: bytes, declared: str | None = None) -> str | None:
    for prefix, media_type in MAGIC:
        if data.startswith(prefix):
            return media_type
    if declared in TEXT_TYPES and _is_text(data, declared):
        return declared
    return None


@dataclass(frozen=True)
class StorageLimits:
    """Per-tenant / per-media-type limits are configuration parameters, not constants."""

    max_bytes_by_media_type: dict[str, int] = field(default_factory=dict)
    default_max_bytes: int = 0
    allowed_media_types: frozenset[str] = frozenset()
    # Per-tenant overrides (take precedence over the media-type limits); configuration only.
    max_bytes_by_tenant: dict[UUID, int] = field(default_factory=dict)
    max_zip_entries: int = 1000
    max_zip_ratio: int = 100  # uncompressed / compressed; decompression-bomb guard
    max_zip_uncompressed_bytes: int = 1 << 30
    max_idempotency_entries: int = 10_000


def _check_zip(data: bytes, limits: StorageLimits) -> None:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            infos = zf.infolist()
    except zipfile.BadZipFile as exc:
        raise QuarantineRejectedError("invalid zip container") from exc
    if len(infos) > limits.max_zip_entries:
        raise QuarantineRejectedError("zip has too many entries")
    total = 0
    for info in infos:
        name = info.filename
        if name.startswith(("/", "\\")) or ".." in name.split("/") or "\\" in name:
            raise QuarantineRejectedError("zip entry path traversal")
        total += info.file_size
    if total > limits.max_zip_uncompressed_bytes or total > limits.max_zip_ratio * max(
        len(data), 1
    ):
        raise QuarantineRejectedError("zip decompression bomb")


def _translate(exc: Exception) -> ObjectStoreError:
    code = str(getattr(exc, "response", {}).get("Error", {}).get("Code", ""))
    if code in {"404", "NoSuchKey", "NotFound"}:
        return ObjectNotFoundError("object not found")
    if code in {"412", "PreconditionFailed"}:
        return ObjectConflictError("object already exists")
    return ObjectStoreError(f"object store failure: {code or type(exc).__name__}")


class S3ObjectStore:
    def __init__(
        self,
        client: Any,
        bucket: str,
        limits: StorageLimits,
        *,
        scheme: str = "s3",
        kms_key_id: str | None = None,
        malware_scanner: Callable[[bytes], bool] | None = None,
    ) -> None:
        # malware_scanner returns True when the content is clean; required for report/audit
        # media in production wiring (scanner engine itself is outside this issue).
        self._scanner = malware_scanner
        self._client = client
        self._bucket = bucket
        self._limits = limits
        self._scheme = scheme
        self._kms_key_id = kms_key_id
        self._idempotent: dict[tuple[UUID, str], StagedObject] = {}

    def _sse(self, classification: str) -> dict[str, str]:
        profile = SSE_BY_CLASSIFICATION.get(classification)
        if profile is None:
            raise ObjectStoreError("invalid classification")
        args = {"ServerSideEncryption": profile}
        if profile == "aws:kms" and self._kms_key_id:
            args["SSEKMSKeyId"] = self._kms_key_id
        return args

    def put_staged(
        self,
        tenant_id: UUID,
        data: bytes,
        *,
        declared_media_type: str,
        classification: str,
        metadata: dict[str, str],
        client_sha256: str | None = None,
        idempotency_key: str | None = None,
    ) -> StagedObject:
        digest = sha256_hex(data)  # server-side; the client checksum is only compared
        cached = self._idempotent.get((tenant_id, idempotency_key)) if idempotency_key else None
        if cached is not None:
            if cached.sha256 != digest:
                raise IntegrityError("idempotency key reused with a different payload")
            return cached
        if client_sha256 is not None and client_sha256 != digest:
            raise IntegrityError("client checksum does not match content")
        sniffed = sniff_media_type(data, declared_media_type)
        if sniffed is None or sniffed != declared_media_type:
            raise QuarantineRejectedError("content does not match declared media type")
        if sniffed not in self._limits.allowed_media_types:
            raise QuarantineRejectedError("media type not allowed")
        limit = self._limits.max_bytes_by_tenant.get(
            tenant_id,
            self._limits.max_bytes_by_media_type.get(sniffed, self._limits.default_max_bytes),
        )
        if len(data) > limit:
            raise QuarantineRejectedError("size limit exceeded")
        if sniffed == "application/zip":
            _check_zip(data, self._limits)
        if self._scanner is not None and not self._scanner(data):
            raise QuarantineRejectedError("malware scan rejected content")
        sse = self._sse(classification)
        clean = sanitize_metadata(metadata, METADATA_KEYS)
        key = new_object_key(tenant_id, "staging")
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=sniffed,
                Metadata={**clean, "sha256": digest},
                IfNoneMatch="*",
                **sse,
            )
        except Exception as exc:
            raise _translate(exc) from exc
        staged = StagedObject(
            tenant_id, key, digest, len(data), sniffed, metadata_hash(clean), classification
        )
        if idempotency_key is not None:
            if len(self._idempotent) >= self._limits.max_idempotency_entries:
                self._idempotent.pop(next(iter(self._idempotent)))
            self._idempotent[(tenant_id, idempotency_key)] = staged
        return staged

    def promote(self, staged: StagedObject, *, expected_sha256: str) -> str:
        validate_object_key(staged.key, staged.tenant_id)
        if staged.sha256 != expected_sha256:
            raise IntegrityError("expected hash differs from staged hash")
        final = promoted_key(staged.key, staged.tenant_id)
        try:
            head = self._client.head_object(Bucket=self._bucket, Key=staged.key)
            if head.get("Metadata", {}).get("sha256") != expected_sha256:
                raise IntegrityError("stored hash differs from expected hash")
            self._client.copy_object(
                Bucket=self._bucket,
                Key=final,
                CopySource={"Bucket": self._bucket, "Key": staged.key},
                MetadataDirective="COPY",
                IfNoneMatch="*",  # compare-and-set: never overwrite an existing target
                **self._sse(staged.classification),
            )
            self._client.delete_object(Bucket=self._bucket, Key=staged.key)
        except IntegrityError:
            raise
        except Exception as exc:
            raise _translate(exc) from exc
        return build_uri(self._scheme, self._bucket, final)

    def _key(self, tenant_id: UUID, storage_uri: str) -> str:
        try:
            _, bucket, key = parse_uri(storage_uri, tenant_id)
        except InvalidObjectKeyError as exc:
            # No observable difference between "missing" and "belongs to another tenant".
            raise ObjectNotFoundError("object not found") from exc
        if bucket != self._bucket:
            raise ObjectNotFoundError("object not found")
        return key

    def get_signed_url(self, tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str:
        if not 0 < ttl_seconds <= 900:
            raise ObjectStoreError("signed URL ttl must be between 1 and 900 seconds")
        key = self._key(tenant_id, storage_uri)
        try:
            url: str = self._client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self._bucket, "Key": key},
                ExpiresIn=ttl_seconds,
            )
        except Exception as exc:
            raise _translate(exc) from exc
        return url

    def head(self, tenant_id: UUID, storage_uri: str) -> StoredObjectInfo:
        key = self._key(tenant_id, storage_uri)
        try:
            resp = self._client.head_object(Bucket=self._bucket, Key=key)
        except Exception as exc:
            raise _translate(exc) from exc
        meta = dict(resp.get("Metadata", {}))
        stored_hash = meta.pop("sha256", "")
        return StoredObjectInfo(
            key=key,
            sha256=stored_hash,
            size_bytes=int(resp["ContentLength"]),
            media_type=str(resp.get("ContentType", "")),
            metadata_hash=metadata_hash(meta),
            encryption_profile=str(resp.get("ServerSideEncryption", "")),
        )

    def delete(self, tenant_id: UUID, storage_uri: str) -> None:
        key = self._key(tenant_id, storage_uri)
        try:
            self._client.delete_object(Bucket=self._bucket, Key=key)
        except Exception as exc:
            raise _translate(exc) from exc
