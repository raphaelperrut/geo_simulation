"""FOUND-0024: versioned RetentionPolicy, GcCandidate and Tombstone, free of ORM or driver.

Extends FOUND-0023 (artifact.py); classes and lifecycles are reused, not redefined.
TTL and windows are configuration parameters per class/tenant, never constants here.
"""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from contexts.storage.domain.artifact import (
    _SHA256,
    LIFECYCLES,
    RETENTION_CLASSES,
    Artifact,
    _require_aware,
    _require_text,
    _require_uuid7,
)

_AUDIT_REFERENCE = re.compile(r"^(?=.{8,160}$)[A-Za-z0-9][A-Za-z0-9._:-]*$")
GC_EXEMPT_CLASSES = frozenset({"audit", "legal_hold"})
GC_ELIGIBLE_CLASSES = RETENTION_CLASSES - GC_EXEMPT_CLASSES


class GcRefusedError(ValueError):
    """Raised when garbage collection is not allowed (hold, exempt class, reference, window)."""


@dataclass(frozen=True)
class Provenance:
    actor: str
    source: str
    recorded_at: datetime

    def __post_init__(self) -> None:
        _require_text(self.actor, "actor")
        _require_text(self.source, "source")
        _require_aware(self.recorded_at, "recorded_at")


@dataclass(frozen=True)
class RetentionPolicy:
    """Versioned policy keyed by (retention_class, publication_state, tenant_id, legal_hold)."""

    policy_id: UUID
    policy_version: int
    tenant_id: UUID
    retention_class: str
    publication_state: str
    legal_hold: bool
    ttl_seconds: int | None
    safety_window_seconds: int
    effective_from: datetime
    provenance: Provenance

    def __post_init__(self) -> None:
        _require_uuid7(self.policy_id, "policy_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        if self.policy_version < 1:
            raise ValueError("policy_version must be positive")
        if self.retention_class not in RETENTION_CLASSES:
            raise ValueError("invalid retention_class")
        if self.publication_state not in LIFECYCLES:
            raise ValueError("invalid publication_state")
        if self.retention_class == "legal_hold" and not self.legal_hold:
            raise ValueError("legal_hold class requires legal_hold=True")
        if self.ttl_seconds is not None and self.ttl_seconds < 1:
            raise ValueError("ttl_seconds must be positive")
        if self.gc_exempt and self.ttl_seconds is not None:
            raise ValueError("legal hold / exempt class prevails over TTL: ttl must be None")
        if self.safety_window_seconds < 1:
            raise ValueError("safety_window_seconds must be positive")
        _require_aware(self.effective_from, "effective_from")

    @property
    def key(self) -> tuple[str, str, UUID, bool]:
        return (self.retention_class, self.publication_state, self.tenant_id, self.legal_hold)

    @property
    def gc_exempt(self) -> bool:
        return self.legal_hold or self.retention_class in GC_EXEMPT_CLASSES


@dataclass(frozen=True)
class ReferenceProof:
    """Evidence that nothing references the artifact: artifacts, lineage and backups."""

    artifact_references: int
    lineage_dependents: int
    backup_references: int
    checked_at: datetime

    def __post_init__(self) -> None:
        _require_aware(self.checked_at, "checked_at")

    @property
    def unreferenced(self) -> bool:
        return self.artifact_references == self.lineage_dependents == self.backup_references == 0


@dataclass(frozen=True)
class GcCandidate:
    artifact_id: UUID
    tenant_id: UUID
    retention_class: str
    legal_hold: bool
    proof: ReferenceProof
    safety_window_started_at: datetime
    eligible_at: datetime
    provenance: Provenance

    def __post_init__(self) -> None:
        _require_uuid7(self.artifact_id, "artifact_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        if self.retention_class not in RETENTION_CLASSES:
            raise ValueError("invalid retention_class")
        _require_aware(self.safety_window_started_at, "safety_window_started_at")
        _require_aware(self.eligible_at, "eligible_at")
        if self.eligible_at <= self.safety_window_started_at:
            raise ValueError("eligible_at must follow the safety window start")


@dataclass(frozen=True)
class Tombstone:
    """DELETED keeps hash, reason, timestamps and audit reference (ARTIFACTS.md section 9)."""

    artifact_id: UUID
    tenant_id: UUID
    sha256: str
    metadata_hash: str
    retention_class: str
    reason: str
    created_at: datetime
    deleted_at: datetime
    audit_reference: str
    provenance: Provenance

    def __post_init__(self) -> None:
        _require_uuid7(self.artifact_id, "artifact_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        for value, name in ((self.sha256, "sha256"), (self.metadata_hash, "metadata_hash")):
            if not _SHA256.match(value):
                raise ValueError(f"{name} must be a lowercase hex SHA-256")
        if self.retention_class not in RETENTION_CLASSES:
            raise ValueError("invalid retention_class")
        _require_text(self.reason, "reason")
        if not 3 <= len(self.reason) <= 500:
            raise ValueError("reason must have 3 to 500 characters")
        _require_text(self.audit_reference, "audit_reference")
        if not _AUDIT_REFERENCE.match(self.audit_reference):
            raise ValueError(
                "audit_reference must match the contract pattern (8 to 160 characters)"
            )
        _require_aware(self.created_at, "created_at")
        _require_aware(self.deleted_at, "deleted_at")
        if self.deleted_at < self.created_at:
            raise ValueError("deleted_at must not precede created_at")


def plan_gc(
    policy: RetentionPolicy,
    artifact: Artifact,
    proof: ReferenceProof,
    now: datetime,
    by: Provenance,
) -> GcCandidate:
    """Candidate only; actual removal happens after eligible_at and always leaves a Tombstone."""
    _require_aware(now, "now")
    if artifact.tenant_id != policy.tenant_id:
        raise GcRefusedError("policy and artifact must belong to the same tenant")
    if artifact.retention_state.retention_class != policy.retention_class:
        raise GcRefusedError("policy does not match the artifact retention_class")
    if policy.gc_exempt:
        raise GcRefusedError("legal hold or audit/legal_hold class is exempt from GC")
    if not proof.unreferenced:
        raise GcRefusedError("artifact, lineage or backup still references the artifact")
    return GcCandidate(
        artifact.artifact_id,
        artifact.tenant_id,
        policy.retention_class,
        policy.legal_hold,
        proof,
        now,
        now + timedelta(seconds=policy.safety_window_seconds),
        by,
    )


def collect(
    candidate: GcCandidate,
    artifact: Artifact,
    reason: str,
    now: datetime,
    audit_reference: str,
    by: Provenance,
) -> Tombstone:
    """Finish GC after the safety window; returns the Tombstone that replaces the bytes."""
    _require_aware(now, "now")
    if candidate.legal_hold or candidate.retention_class in GC_EXEMPT_CLASSES:
        raise GcRefusedError("legal hold or exempt class prevails over GC")
    if not candidate.proof.unreferenced:
        raise GcRefusedError("reference proof is not clean")
    if now < candidate.eligible_at:
        raise GcRefusedError("safety window has not elapsed")
    if (artifact.artifact_id, artifact.tenant_id) != (candidate.artifact_id, candidate.tenant_id):
        raise GcRefusedError("candidate does not match the artifact")
    return Tombstone(
        artifact.artifact_id,
        artifact.tenant_id,
        artifact.sha256,
        artifact.metadata_hash,
        candidate.retention_class,
        reason,
        artifact.created_at,
        now,
        audit_reference,
        by,
    )
