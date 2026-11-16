"""FOUND-0023: immutable Artifact, ArtifactRelation and acyclic lineage, free of ORM or driver."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

# Vocabularies mirror the shared Artifact Contract v2.1 (artifact.schema.json); not redefined there.
ARTIFACT_TYPES = frozenset(
    {
        "COG",
        "GEOTIFF",
        "MASK",
        "VECTOR",
        "AUDIT",
        "REPORT",
        "THUMBNAIL",
        "PREVIEW",
        "PROMPT_BUNDLE",
        "EXECUTION_PLAN",
        "LOG",
        "TEMPORARY",
    }
)
CLASSIFICATIONS = frozenset({"PUBLIC", "INTERNAL", "SENSITIVE", "RESTRICTED"})
RELATION_TYPES = frozenset(
    {
        "DERIVED_FROM",
        "MASK_FOR",
        "PREVIEW_OF",
        "THUMBNAIL_OF",
        "REPORTS_ON",
        "VALIDATES",
        "SUPERSEDES",
        "COMPOSED_FROM",
        "EXPORTED_FROM",
        "GENERATED_BY_PROMPT_BUNDLE",
        "GENERATED_BY_EXECUTION_PLAN",
    }
)
LIFECYCLES = frozenset(
    {
        "STAGED",
        "VALIDATING",
        "AVAILABLE",
        "SUPERSEDED",
        "QUARANTINED",
        "DELETION_PENDING",
        "DELETED",
    }
)
RETENTION_CLASSES = frozenset(
    {"ephemeral", "project", "audit", "legal_hold", "benchmark", "model_cache"}
)
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_STORAGE_URI = re.compile(r"^(s3|minio|artifact)://.+")


class LineageCycleError(ValueError):
    """Raised when a relation would make the lineage graph cyclic (it must be a DAG)."""


def _require_uuid7(value: UUID, name: str) -> None:
    if value.version != 7:
        raise ValueError(f"{name} must be a UUIDv7")


def _require_aware(value: datetime, name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")


def _require_text(value: str, name: str) -> None:
    if not value.strip():
        raise ValueError(f"{name} must not be blank")


@dataclass(frozen=True)
class RetentionState:
    """Minimal retention data the Artifact needs; classes, tombstones and GC are FOUND-0024."""

    retention_class: str
    lifecycle: str

    def __post_init__(self) -> None:
        if self.retention_class not in RETENTION_CLASSES:
            raise ValueError("invalid retention_class")
        if self.lifecycle not in LIFECYCLES:
            raise ValueError("invalid lifecycle")


@dataclass(frozen=True)
class Artifact:
    """Immutable stored object metadata; any change is a new Artifact plus a lineage relation."""

    artifact_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    owner: str
    artifact_type: str
    media_type: str
    storage_uri: str
    size_bytes: int
    sha256: str
    metadata_hash: str
    classification: str
    retention_state: RetentionState
    created_at: datetime
    updated_at: datetime
    version: int = 1

    def __post_init__(self) -> None:
        _require_uuid7(self.artifact_id, "artifact_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        _require_uuid7(self.organization_id, "organization_id")
        if self.project_id is not None:
            _require_uuid7(self.project_id, "project_id")
        _require_text(self.owner, "owner")
        if self.artifact_type not in ARTIFACT_TYPES:
            raise ValueError("invalid artifact_type")
        _require_text(self.media_type, "media_type")
        if not _STORAGE_URI.match(self.storage_uri):
            raise ValueError("storage_uri must be a controlled s3/minio/artifact URI")
        if self.size_bytes < 0:
            raise ValueError("size_bytes must not be negative")
        for value, name in ((self.sha256, "sha256"), (self.metadata_hash, "metadata_hash")):
            if not _SHA256.match(value):
                raise ValueError(f"{name} must be a lowercase hex SHA-256")
        if self.classification not in CLASSIFICATIONS:
            raise ValueError("invalid classification")
        _require_aware(self.created_at, "created_at")
        _require_aware(self.updated_at, "updated_at")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at must not precede created_at")
        if self.version < 1:
            raise ValueError("version must be positive")


@dataclass(frozen=True)
class ArtifactRelation:
    """Directed edge: source `relation` target (e.g. source DERIVED_FROM target)."""

    source_artifact_id: UUID
    target_artifact_id: UUID
    relation: str
    tenant_id: UUID
    created_at: datetime

    def __post_init__(self) -> None:
        _require_uuid7(self.source_artifact_id, "source_artifact_id")
        _require_uuid7(self.target_artifact_id, "target_artifact_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        if self.relation not in RELATION_TYPES:
            raise ValueError("invalid relation")
        _require_aware(self.created_at, "created_at")


@dataclass(frozen=True)
class ArtifactLineage:
    """Tenant-scoped acyclic set of relations; adding returns a new lineage."""

    relations: tuple[ArtifactRelation, ...] = ()

    def __post_init__(self) -> None:
        for index, rel in enumerate(self.relations):
            _check_acyclic(self.relations[:index], rel)

    def add(self, relation: ArtifactRelation) -> "ArtifactLineage":
        _check_acyclic(self.relations, relation)
        return ArtifactLineage((*self.relations, relation))

    def ancestors(self, artifact_id: UUID) -> frozenset[UUID]:
        """Every artifact reachable from artifact_id following source -> target edges."""
        seen: set[UUID] = set()
        stack = [artifact_id]
        while stack:
            current = stack.pop()
            for rel in self.relations:
                if rel.source_artifact_id == current and rel.target_artifact_id not in seen:
                    seen.add(rel.target_artifact_id)
                    stack.append(rel.target_artifact_id)
        return frozenset(seen)


def _check_acyclic(existing: Iterable[ArtifactRelation], new: ArtifactRelation) -> None:
    current = tuple(existing)
    if current and current[0].tenant_id != new.tenant_id:
        raise ValueError("lineage must not cross tenants")
    if new.source_artifact_id == new.target_artifact_id:
        raise LineageCycleError("self relation creates a cycle")
    if new.source_artifact_id in ArtifactLineage(current).ancestors(new.target_artifact_id):
        raise LineageCycleError("relation creates a cycle")


def supersede(
    old: Artifact, new: Artifact, now: datetime
) -> tuple[ArtifactRelation, ArtifactLineage]:
    """Update is a new Artifact: returns the SUPERSEDES relation (new -> old); old is untouched."""
    if (new.tenant_id, new.organization_id) != (old.tenant_id, old.organization_id):
        raise ValueError("superseding artifact must stay in the same tenant and organization")
    relation = ArtifactRelation(new.artifact_id, old.artifact_id, "SUPERSEDES", old.tenant_id, now)
    return relation, ArtifactLineage((relation,))
