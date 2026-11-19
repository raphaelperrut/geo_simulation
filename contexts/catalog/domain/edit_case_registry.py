"""Catalog-owned immutable persistence projection; the public schema owns validation.

Construct only after validating the complete v2 definition and authorization in the
calling application. This value object does not run workflows, sign or persist.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

EDIT_CASE_EVENTS = frozenset(
    {
        "EditCaseCreated",
        "EditCaseVersioned",
        "EditCaseSubmittedForReview",
        "EditCaseApproved",
        "EditCasePublished",
        "EditCaseStateChanged",
        "EditCaseBlocked",
        "EditCaseDeprecated",
        "EditCaseRetired",
        "EditCaseRollbackActivated",
    }
)
STATES = frozenset(
    {"DRAFT", "EXPERIMENTAL", "REVIEW", "APPROVED", "DEPRECATED", "RETIRED", "BLOCKED"}
)
# EDIT_CASE_REGISTRY.md section 3.2; any active state may also move to BLOCKED.
ALLOWED_TRANSITIONS = frozenset(
    {
        ("DRAFT", "EXPERIMENTAL"),
        ("EXPERIMENTAL", "REVIEW"),
        ("REVIEW", "APPROVED"),
        ("APPROVED", "DEPRECATED"),
        ("DEPRECATED", "RETIRED"),
        ("BLOCKED", "REVIEW"),
        ("APPROVED", "REVIEW"),
    }
    | {
        (state, "BLOCKED")
        for state in ("DRAFT", "EXPERIMENTAL", "REVIEW", "APPROVED", "DEPRECATED")
    }
)
MEDIA_TYPE = "application/vnd.geosaas.edit-case-definition+json"
ARTIFACT_TYPE = "EDIT_CASE_DEFINITION"


def is_valid_transition(origin: str, destination: str) -> bool:
    """Jumps not listed in the specification are invalid; RETIRED is terminal."""
    return (origin, destination) in ALLOWED_TRANSITIONS


@dataclass(frozen=True)
class EditCaseRegistryEntry:
    """Thin Artifact/lineage binding, independent of application and adapters."""

    artifact_id: UUID
    edit_case_id: str
    edit_case_version: str
    state: str
    state_revision: int
    content_hash: str
    evidence_artifact_ids: tuple[str, ...]
    source_request_id: str
    correlation_id: str
    actor_id: str
    created_at: datetime
    storage_path: str
    tenant_id: str | None = None
    event_type: str = "EditCasePublished"
    artifact_type: str = ARTIFACT_TYPE
    media_type: str = MEDIA_TYPE

    def __post_init__(self) -> None:
        if not isinstance(self.artifact_id, UUID) or self.artifact_id.version != 7:
            raise ValueError("artifact_id must be UUIDv7")
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        if isinstance(self.state_revision, bool) or self.state_revision < 1:
            raise ValueError("state_revision must be positive")
        if not re.fullmatch(r"[a-f0-9]{64}", self.content_hash):
            raise ValueError("content_hash must be lowercase SHA-256")
        if self.state not in STATES:
            raise ValueError("unsupported lifecycle state")
        if self.event_type not in EDIT_CASE_EVENTS:
            raise ValueError("unsupported outbox event")
        if self.artifact_type != ARTIFACT_TYPE or self.media_type != MEDIA_TYPE:
            raise ValueError("invalid Artifact binding")
        for field in (
            "edit_case_id",
            "edit_case_version",
            "source_request_id",
            "correlation_id",
            "actor_id",
            "storage_path",
        ):
            if not getattr(self, field).strip():
                raise ValueError(f"{field} must not be blank")
        if self.tenant_id is not None and not self.tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        if not isinstance(self.evidence_artifact_ids, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.evidence_artifact_ids
        ):
            raise ValueError("evidence_artifact_ids must be an immutable tuple of IDs")

    def require_scope(self, tenant_id: str | None) -> None:
        """Scope equality is necessary; callers must separately authorize the principal.

        Global catalog entries (tenant_id None) are only visible to the global scope.
        """
        if tenant_id != self.tenant_id:
            raise ValueError("cross-scope Edit Case binding")
