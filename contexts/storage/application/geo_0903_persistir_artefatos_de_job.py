"""GEO-0903: persist the artifacts of a job (patch, mask, scribble, prompt, output, overlay, log).

The object goes through ``ObjectStorePort`` (staging, then promotion) and only then is the row
written. When the row cannot be written the promoted object is deleted again (compensation) so no
orphan stays behind. ``job_id`` is an opaque id owned by Processing: Storage never imports it.
"""

import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from contexts.storage.application.ports import ObjectStoreError, ObjectStorePort
from contexts.storage.domain.artifact import ARTIFACT_TYPES, CLASSIFICATIONS
from contexts.storage.domain.retention import Provenance, Tombstone

# Issue role -> Artifact contract type.
ROLE_ARTIFACT_TYPES: dict[str, str] = {
    "patch": "GEOTIFF",
    "mask": "MASK",
    "scribble": "MASK",
    "prompt": "PROMPT_BUNDLE",
    "output": "GEOTIFF",
    "overlay": "COG",
    "log": "LOG",
}
_PRODUCER = "job-artifacts"


class JobArtifactValidationError(ValueError):
    """Invalid role or classification; raised before anything is written."""


class JobArtifactPersistenceError(Exception):
    """The artifact row could not be stored; the promoted object was removed again."""


@dataclass(frozen=True)
class JobArtifactRecord:
    artifact_id: UUID
    tenant_id: UUID
    project_id: UUID
    job_id: UUID
    role: str
    artifact_type: str
    storage_uri: str
    sha256: str
    size_bytes: int
    media_type: str
    classification: str
    created_at: datetime


@dataclass(frozen=True)
class JobArtifactTombstoneRecord:
    artifact_id: UUID
    tenant_id: UUID
    project_id: UUID
    job_id: UUID
    role: str
    sha256: str
    metadata_hash: str
    retention_class: str
    reason: str
    audit_reference: str
    created_at: datetime
    deleted_at: datetime | None
    provenance: Provenance

    def __post_init__(self) -> None:
        # Validate the deletion data even while the deletion timestamp is still pending.
        Tombstone(
            self.artifact_id,
            self.tenant_id,
            self.sha256,
            self.metadata_hash,
            self.retention_class,
            self.reason,
            self.created_at,
            self.deleted_at if self.deleted_at is not None else self.provenance.recorded_at,
            self.audit_reference,
            self.provenance,
        )

    @property
    def state(self) -> str:
        return "PENDING" if self.deleted_at is None else "DELETED"


class JobArtifactWriterPort(Protocol):
    def insert(self, record: JobArtifactRecord) -> None: ...

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]: ...


class JobArtifactRepositoryPort(JobArtifactWriterPort, Protocol):
    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]: ...

    def list_created_before(
        self,
        tenant_id: UUID,
        cutoff: datetime,
        limit: int,
        *,
        exclude_tombstones: bool = False,
        after: tuple[datetime, UUID] | None = None,
    ) -> list[JobArtifactRecord]: ...

    def insert_tombstone(
        self, record: JobArtifactTombstoneRecord
    ) -> JobArtifactTombstoneRecord: ...

    def list_tombstoned_ids(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]: ...

    def list_ids_with_tombstone(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        """Find artifacts hidden from reads by either PENDING or DELETED tombstones."""
        ...

    def list_pending_tombstones(
        self,
        tenant_id: UUID,
        limit: int,
        *,
        project_id: UUID | None = None,
        created_before: datetime | None = None,
    ) -> list[JobArtifactTombstoneRecord]: ...


def _new_id() -> UUID:
    """Time-ordered UUIDv7 (RFC 9562); Storage keeps its own so it never imports Processing."""
    raw = bytearray(int(time.time() * 1000).to_bytes(6, "big") + secrets.token_bytes(10))
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


class JobArtifactService:
    def __init__(
        self,
        store: ObjectStorePort,
        repository: JobArtifactWriterPort,
        *,
        new_id: Callable[[], UUID] = _new_id,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._store = store
        self._repository = repository
        self._new_id = new_id
        self._clock = clock

    def persist_job_artifact(
        self,
        tenant_id: UUID,
        project_id: UUID,
        job_id: UUID,
        role: str,
        data: bytes,
        media_type: str,
        classification: str,
    ) -> JobArtifactRecord:
        artifact_type = ROLE_ARTIFACT_TYPES.get(role)
        if artifact_type is None or artifact_type not in ARTIFACT_TYPES:
            raise JobArtifactValidationError("invalid role")
        if classification not in CLASSIFICATIONS:
            raise JobArtifactValidationError("invalid classification")
        staged = self._store.put_staged(
            tenant_id,
            data,
            declared_media_type=media_type,
            classification=classification,
            metadata={"artifact-type": artifact_type, "producer": _PRODUCER},
        )
        storage_uri = self._store.promote(staged, expected_sha256=staged.sha256)
        record = JobArtifactRecord(
            artifact_id=self._new_id(),
            tenant_id=tenant_id,
            project_id=project_id,
            job_id=job_id,
            role=role,
            artifact_type=artifact_type,
            storage_uri=storage_uri,
            sha256=staged.sha256,
            size_bytes=staged.size_bytes,
            media_type=staged.media_type,
            classification=classification,
            created_at=self._clock(),
        )
        try:
            self._repository.insert(record)
        except Exception as error:
            try:
                self._store.delete(tenant_id, storage_uri)
            except ObjectStoreError as cleanup:
                raise JobArtifactPersistenceError(
                    "artifact row not stored and cleanup of the promoted object failed"
                ) from cleanup
            raise JobArtifactPersistenceError(
                "artifact row not stored; promoted object removed"
            ) from error
        return record

    def list_job_artifacts(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        return self._repository.list_by_job(tenant_id, job_id)
