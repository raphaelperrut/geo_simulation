"""AI-owned immutable persistence projection; the public schema owns bundle validation.

Construct only after validating the complete v2 bundle and authorization in the
calling application. This value object does not compile, sign, or persist prompts.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

BUNDLE_EVENTS = frozenset(
    {
        "PromptBundleCompiled",
        "PromptBundleSigned",
        "PromptBundleRejected",
        "PromptBundleRevoked",
        "PromptBundleMigrated",
    }
)
MEDIA_TYPE = "application/vnd.geosaas.prompt-bundle+json"


@dataclass(frozen=True)
class PromptBundle:
    """Thin Artifact/lineage binding, independent of application and adapters."""

    artifact_id: UUID
    prompt_bundle_id: str
    revision: int
    tenant_id: str
    organization_id: str
    project_id: str
    payload_hash: str
    compiler_id: str
    compiler_version: str
    template_snapshot_id: str
    input_artifact_ids: tuple[str, ...]
    source_request_id: str
    correlation_id: str
    created_at: datetime
    storage_path: str
    event_type: str = "PromptBundleCompiled"
    artifact_type: str = "PROMPT_BUNDLE"
    media_type: str = MEDIA_TYPE

    def __post_init__(self) -> None:
        if not isinstance(self.artifact_id, UUID) or self.artifact_id.version != 7:
            raise ValueError("artifact_id must be UUIDv7")
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        if isinstance(self.revision, bool) or self.revision < 1:
            raise ValueError("revision must be positive")
        if not re.fullmatch(r"[a-f0-9]{64}", self.payload_hash):
            raise ValueError("payload_hash must be lowercase SHA-256")
        if self.event_type not in BUNDLE_EVENTS:
            raise ValueError("unsupported outbox event")
        if self.artifact_type != "PROMPT_BUNDLE" or self.media_type != MEDIA_TYPE:
            raise ValueError("invalid Artifact binding")
        for field in (
            "prompt_bundle_id",
            "tenant_id",
            "organization_id",
            "project_id",
            "compiler_id",
            "compiler_version",
            "template_snapshot_id",
            "source_request_id",
            "correlation_id",
            "storage_path",
        ):
            if not getattr(self, field).strip():
                raise ValueError(f"{field} must not be blank")
        if not isinstance(self.input_artifact_ids, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.input_artifact_ids
        ):
            raise ValueError("input_artifact_ids must be an immutable tuple of IDs")

    def require_scope(self, tenant_id: str, organization_id: str, project_id: str) -> None:
        """Scope equality is necessary; callers must separately authorize the principal."""
        if (tenant_id, organization_id, project_id) != (
            self.tenant_id,
            self.organization_id,
            self.project_id,
        ):
            raise ValueError("cross-scope PromptBundle binding")
