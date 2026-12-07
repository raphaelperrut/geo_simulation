"""GEO-0901: collect ephemeral preview bytes under ADR-086."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Literal, Protocol, TypedDict
from uuid import UUID

from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactRepositoryPort,
    JobArtifactTombstoneRecord,
)
from contexts.storage.application.ports import ObjectNotFoundError, ObjectStorePort
from contexts.storage.domain.artifact import _require_aware
from contexts.storage.domain.retention import GcRefusedError, Provenance, ReferenceProof

_PREVIEW_ROLES = frozenset({"patch", "mask", "output", "overlay"})
_Outcome = Literal["deleted", "already_missing", "held", "skipped_unproven", "failed"]


class LegalHoldPort(Protocol):
    def is_held(self, tenant_id: UUID, project_id: UUID, artifact_id: UUID) -> bool: ...


class NoLegalHold:
    def is_held(self, tenant_id: UUID, project_id: UUID, artifact_id: UUID) -> bool:
        return False


class ReferenceProofPort(Protocol):
    def verify(self, artifact: JobArtifactRecord) -> ReferenceProof | None:
        """Return proof only for an artifact of a prepare_preview job in the same scope."""
        ...


class CollectionSummary(TypedDict):
    examined: int
    deleted: int
    already_missing: int
    held: int
    skipped_unproven: int
    failed: int


class PreviewCollector:
    def __init__(
        self,
        repository: JobArtifactRepositoryPort,
        store: ObjectStorePort,
        references: ReferenceProofPort,
        tenant_id: UUID,
        *,
        legal_hold: LegalHoldPort | None = None,
    ) -> None:
        self._repository = repository
        self._store = store
        self._references = references
        self._tenant_id = tenant_id
        self._legal_hold = legal_hold if legal_hold is not None else NoLegalHold()
        # Advance past rows that cannot be collected so they do not starve later batches.
        self._after: tuple[datetime, UUID] | None = None

    def collect_expired(
        self, now: datetime, retention_days: int, safety_window_hours: int = 24, *, limit: int
    ) -> CollectionSummary:
        _require_aware(now, "now")
        if retention_days < 1 or safety_window_hours < 24:
            raise ValueError(
                "collection requires a positive retention and at least 24 hours of safety"
            )
        # The repository uses an exclusive cutoff. PostgreSQL timestamps have microsecond precision.
        cutoff = now - timedelta(days=retention_days, hours=safety_window_hours)
        return self._collect(
            self._tenant_id,
            None,
            now,
            limit,
            cutoff,
            f"expired-{retention_days}d",
            "maintenance_sweep",
        )

    def clear_project(self, tenant_id: UUID, project_id: UUID, limit: int) -> CollectionSummary:
        return self._collect(
            tenant_id, project_id, datetime.now(UTC), limit, None, "manual-clear", "owner"
        )

    def _collect(
        self,
        tenant_id: UUID,
        project_id: UUID | None,
        now: datetime,
        limit: int,
        cutoff: datetime | None,
        reason: str,
        actor: str,
    ) -> CollectionSummary:
        summary: CollectionSummary = {
            "examined": 0,
            "deleted": 0,
            "already_missing": 0,
            "held": 0,
            "skipped_unproven": 0,
            "failed": 0,
        }
        if limit <= 0:
            return summary
        before = None if cutoff is None else cutoff + timedelta(microseconds=1)
        pending = self._repository.list_pending_tombstones(
            tenant_id, limit, project_id=project_id, created_before=before
        )
        for record in pending:
            if (
                record.tenant_id != tenant_id
                or (project_id is not None and record.project_id != project_id)
                or (cutoff is not None and record.created_at > cutoff)
            ):
                continue
            summary["examined"] += 1
            try:
                artifact = next(
                    item
                    for item in self._repository.list_by_job(tenant_id, record.job_id)
                    if item.artifact_id == record.artifact_id
                    and item.tenant_id == tenant_id
                    and item.job_id == record.job_id
                    and item.project_id == record.project_id
                )
                outcome = self._collect_one(artifact, now, reason, actor, record)
            except Exception:
                outcome = "failed"
            summary[outcome] += 1

        remaining = limit - summary["examined"]
        if remaining <= 0:
            return summary
        if project_id is None:
            assert before is not None
            artifacts = self._repository.list_created_before(
                tenant_id, before, remaining, exclude_tombstones=True, after=self._after
            )
            self._after = (
                (artifacts[-1].created_at, artifacts[-1].artifact_id)
                if len(artifacts) == remaining
                else None
            )
        else:
            candidates = self._repository.list_by_project(tenant_id, project_id)
            excluded = self._repository.list_tombstoned_ids(
                tenant_id, [item.artifact_id for item in candidates]
            )
            excluded.update(record.artifact_id for record in pending)
            artifacts = [item for item in candidates if item.artifact_id not in excluded]

        for artifact in artifacts:
            if (
                artifact.tenant_id != tenant_id
                or (project_id is not None and artifact.project_id != project_id)
                or (cutoff is not None and artifact.created_at > cutoff)
            ):
                continue
            summary["examined"] += 1
            summary[self._collect_one(artifact, now, reason, actor)] += 1
            if summary["examined"] == limit:
                break
        return summary

    def _collect_one(
        self,
        artifact: JobArtifactRecord,
        now: datetime,
        reason: str,
        actor: str,
        pending: JobArtifactTombstoneRecord | None = None,
    ) -> _Outcome:
        try:
            if artifact.role not in _PREVIEW_ROLES:
                return "skipped_unproven"
            if self._legal_hold.is_held(
                artifact.tenant_id, artifact.project_id, artifact.artifact_id
            ):
                return "held"
            proof = self._references.verify(artifact)
            if proof is None or not proof.unreferenced:
                raise GcRefusedError("preview has no clean reference proof")
            return self._delete(artifact, now, reason, actor, pending)
        except GcRefusedError:
            return "skipped_unproven"
        except Exception:
            return "failed"

    def _delete(
        self,
        artifact: JobArtifactRecord,
        now: datetime,
        reason: str,
        actor: str,
        pending: JobArtifactTombstoneRecord | None,
    ) -> _Outcome:
        outcome: _Outcome = "deleted"
        try:
            info = self._store.head(artifact.tenant_id, artifact.storage_uri)
        except ObjectNotFoundError:
            if pending is None:
                return "already_missing"
            outcome = "already_missing"
        else:
            if info.sha256 != artifact.sha256:
                return "failed"
            if pending is None:
                pending = self._repository.insert_tombstone(
                    JobArtifactTombstoneRecord(
                        artifact.artifact_id,
                        artifact.tenant_id,
                        artifact.project_id,
                        artifact.job_id,
                        artifact.role,
                        artifact.sha256,
                        info.metadata_hash,
                        "ephemeral",
                        reason,
                        f"geo-0901:collect:{artifact.artifact_id}",
                        artifact.created_at,
                        None,
                        Provenance(actor, "geo-0901", now),
                    )
                )
            if pending.metadata_hash != info.metadata_hash:
                return "failed"

        assert pending is not None
        if (
            pending.tenant_id,
            pending.project_id,
            pending.job_id,
            pending.role,
            pending.sha256,
        ) != (
            artifact.tenant_id,
            artifact.project_id,
            artifact.job_id,
            artifact.role,
            artifact.sha256,
        ):
            return "failed"
        try:
            self._store.delete(artifact.tenant_id, artifact.storage_uri)
        except ObjectNotFoundError:
            outcome = "already_missing"
        self._repository.insert_tombstone(
            replace(
                pending, deleted_at=now, provenance=replace(pending.provenance, recorded_at=now)
            )
        )
        return outcome
