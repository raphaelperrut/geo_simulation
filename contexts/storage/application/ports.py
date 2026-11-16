"""FOUND-0025: object store port owned by Storage; no SDK types cross this boundary."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class ObjectStoreError(Exception):
    """Base domain error for any object store failure (SDK errors are translated to it)."""


class ObjectNotFoundError(ObjectStoreError):
    """The object does not exist for this tenant."""


class ObjectConflictError(ObjectStoreError):
    """Compare-and-set failed or the target already exists; objects are never overwritten."""


class IntegrityError(ObjectStoreError):
    """SHA-256 mismatch between client claim/stored object and server-computed hash."""


class QuarantineRejectedError(ObjectStoreError):
    """Staged content failed validation (media type, size limit) and stays quarantined."""


@dataclass(frozen=True)
class StagedObject:
    tenant_id: UUID
    key: str
    sha256: str
    size_bytes: int
    media_type: str
    metadata_hash: str
    classification: str


@dataclass(frozen=True)
class StoredObjectInfo:
    key: str
    sha256: str
    size_bytes: int
    media_type: str
    metadata_hash: str
    encryption_profile: str


class ObjectStorePort(Protocol):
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
    ) -> StagedObject: ...

    def promote(self, staged: StagedObject, *, expected_sha256: str) -> str:
        """Compare-and-set staging -> immutable key; returns the opaque storage_uri."""
        ...

    def get_signed_url(self, tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str: ...

    def head(self, tenant_id: UUID, storage_uri: str) -> StoredObjectInfo: ...

    def delete(self, tenant_id: UUID, storage_uri: str) -> None: ...
