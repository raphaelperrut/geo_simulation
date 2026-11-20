"""FOUND-0050: BackupSet and RestorePoint covering database, objects, configs and manifests.

Extends FOUND-0023 (artifact.py) helpers. Contract only: no driver, job or schedule here;
RPO/RTO and schedules are configuration. A BackupSet is immutable and tenant-scoped.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from contexts.storage.domain.artifact import (
    _SHA256,
    _require_aware,
    _require_text,
    _require_uuid7,
)

COVERAGE_KINDS = frozenset({"database", "objects", "configs", "manifests"})
BACKUP_STATUSES = frozenset({"COMPLETE", "FAILED"})
RESTORE_STATUSES = frozenset({"REQUESTED", "VERIFYING", "RESTORED", "FAILED"})


class RestoreRefusedError(ValueError):
    """Raised when a restore is not allowed (tenant mismatch, incomplete coverage/verification)."""


@dataclass(frozen=True)
class CoverageItem:
    kind: str
    source_ref: str
    sha256: str
    size_bytes: int

    def __post_init__(self) -> None:
        if self.kind not in COVERAGE_KINDS:
            raise ValueError("invalid coverage kind")
        _require_text(self.source_ref, "source_ref")
        if not _SHA256.match(self.sha256):
            raise ValueError("sha256 must be 64 lowercase hex chars")
        if self.size_bytes < 0:
            raise ValueError("size_bytes must not be negative")


@dataclass(frozen=True)
class BackupSet:
    backup_set_id: UUID
    tenant_id: UUID
    consistency_point_at: datetime
    completed_at: datetime
    coverage: tuple[CoverageItem, ...]
    status: str = "COMPLETE"

    def __post_init__(self) -> None:
        _require_uuid7(self.backup_set_id, "backup_set_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        _require_aware(self.consistency_point_at, "consistency_point_at")
        _require_aware(self.completed_at, "completed_at")
        if self.completed_at < self.consistency_point_at:
            raise ValueError("completed_at must not precede consistency_point_at")
        if self.status not in BACKUP_STATUSES:
            raise ValueError("invalid backup status")
        kinds = {item.kind for item in self.coverage}
        if self.status == "COMPLETE" and kinds != COVERAGE_KINDS:
            raise ValueError("COMPLETE backup must cover database, objects, configs and manifests")


@dataclass(frozen=True)
class Verification:
    database_verified: bool = False
    objects_verified: bool = False
    configs_verified: bool = False
    manifests_verified: bool = False
    consistency_checked: bool = False

    @property
    def complete(self) -> bool:
        return all(
            (
                self.database_verified,
                self.objects_verified,
                self.configs_verified,
                self.manifests_verified,
                self.consistency_checked,
            )
        )


@dataclass(frozen=True)
class RestorePoint:
    restore_point_id: UUID
    backup_set_id: UUID
    tenant_id: UUID
    status: str
    verification: Verification
    requested_at: datetime
    restored_at: datetime | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.restore_point_id, "restore_point_id")
        _require_uuid7(self.backup_set_id, "backup_set_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        _require_aware(self.requested_at, "requested_at")
        if self.status not in RESTORE_STATUSES:
            raise ValueError("invalid restore status")
        if self.status == "RESTORED":
            if self.restored_at is None:
                raise ValueError("RESTORED requires restored_at")
            _require_aware(self.restored_at, "restored_at")
            if not self.verification.complete:
                raise RestoreRefusedError("RESTORED requires every plane verified and consistency")


def plan_restore(backup: BackupSet, restore_point_id: UUID, requested_at: datetime) -> RestorePoint:
    """Create a REQUESTED restore point; only COMPLETE backups of the same tenant are restorable."""
    if backup.status != "COMPLETE":
        raise RestoreRefusedError("only COMPLETE backup sets can be restored")
    return RestorePoint(
        restore_point_id,
        backup.backup_set_id,
        backup.tenant_id,
        "REQUESTED",
        Verification(),
        requested_at,
    )
