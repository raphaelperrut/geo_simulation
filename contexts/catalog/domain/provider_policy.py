"""Catalog-owned immutable Provider Policy values (the single ProviderPolicy model).

Construct only after validating the policy against the shared provider-policy schema
and authorizing the caller. These value objects do not run workflows, store or sign.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

DECISIONS = frozenset({"ALLOW", "DENY", "REQUIRE_ATTESTATION"})
CAPABILITIES = (
    "can_view",
    "can_cache_temporarily",
    "can_persist_source_pixels",
    "can_use_for_inference",
    "can_create_derivative",
    "can_export_composite",
    "can_export_source_pixels",
)
ARTIFACT_TYPE = "PROVIDER_POLICY"
MEDIA_TYPE = "application/vnd.geosaas.provider-policy+json"
TEXT_HASH_PATTERN = re.compile(r"[0-9a-f]{64}")


def _require_uuid7(value: UUID, field: str) -> None:
    if not isinstance(value, UUID) or value.version != 7:
        raise ValueError(f"{field} must be UUIDv7")


def _require_aware(value: datetime, field: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")


def _require_text(owner: object, *fields: str) -> None:
    for field in fields:
        value = getattr(owner, field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must not be blank")


@dataclass(frozen=True)
class ProviderPolicy:
    """Capabilities, TTL and default decision of one provider policy version."""

    artifact_id: UUID
    provider_policy_id: str
    provider_id: str
    policy_version: str
    effective_from: datetime
    can_view: bool
    can_cache_temporarily: bool
    can_persist_source_pixels: bool
    can_use_for_inference: bool
    can_create_derivative: bool
    can_export_composite: bool
    can_export_source_pixels: bool
    maximum_cache_ttl_seconds: int
    required_attestation: bool
    default_decision: str = "DENY"
    effective_until: datetime | None = None
    tenant_id: str | None = None
    owner_exception: bool = False
    attestation_gated_capabilities: frozenset[str] | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.artifact_id, "artifact_id")
        _require_text(self, "provider_policy_id", "provider_id", "policy_version")
        _require_aware(self.effective_from, "effective_from")
        if self.effective_until is not None:
            _require_aware(self.effective_until, "effective_until")
            if self.effective_until <= self.effective_from:
                raise ValueError("effective_until must be after effective_from")
        for name in (*CAPABILITIES, "required_attestation"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be boolean")
        ttl = self.maximum_cache_ttl_seconds
        if isinstance(ttl, bool) or not isinstance(ttl, int) or ttl < 0:
            raise ValueError("maximum_cache_ttl_seconds must be a non-negative integer")
        if self.default_decision not in DECISIONS:
            raise ValueError("unsupported default_decision")
        if self.tenant_id is not None and not self.tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        if not isinstance(self.owner_exception, bool):
            raise ValueError("owner_exception must be boolean")
        gated = self.attestation_gated_capabilities
        if gated is not None and (
            not isinstance(gated, frozenset)
            or not all(isinstance(c, str) and c in CAPABILITIES for c in gated)
        ):
            raise ValueError("attestation_gated_capabilities must be a frozenset of CAPABILITIES")
        if self.owner_exception and (
            not self.required_attestation or self.default_decision == "ALLOW"
        ):
            raise ValueError("owner_exception requires required_attestation and never ALLOW")

    @property
    def is_visual_only(self) -> bool:
        """True when viewing is the only granted capability (Google Satellite baseline)."""
        return self.can_view and not any(getattr(self, name) for name in CAPABILITIES[1:])

    def require_scope(self, tenant_id: str | None) -> None:
        """Scope equality is necessary; callers must separately authorize the principal."""
        if tenant_id != self.tenant_id:
            raise ValueError("cross-scope Provider Policy binding")

    def evaluate(
        self,
        capability: str,
        at: datetime,
        attestation: LicenseAttestation | None = None,
        *,
        authenticated_principal_id: str | None = None,
        authorized_project_id: str | None = None,
        source_id: str | None = None,
        expected_text_hash: str | None = None,
        cache_age_seconds: float = 0,
    ) -> str:
        """Fail-closed decision for one capability at ``at``; the only reader of the flags.

        Order: validity window, capability flag, cache limit, then the attestation prerequisite.
        Anything not explicitly granted is ``DENY``; ``default_decision`` can only tighten
        (``REQUIRE_ATTESTATION``) and never grants a capability whose flag is false. The
        decision is valid for this evaluation only and must not be cached beyond
        ``maximum_cache_ttl_seconds``.
        """
        _require_aware(at, "at")
        if capability not in CAPABILITIES:
            return "DENY"
        if at < self.effective_from:
            return "DENY"
        if self.effective_until is not None and at >= self.effective_until:
            return "DENY"
        needs_attestation = (
            self.required_attestation or self.default_decision == "REQUIRE_ATTESTATION"
        )
        gated = self.attestation_gated_capabilities
        if gated is not None and capability not in gated:
            # Domain-only scope: attestation is required just for the gated capabilities;
            # the policy flag, not the attestation, still decides whether it exists at all.
            needs_attestation = False
        if getattr(self, capability) is not True:
            return "DENY"
        if capability == "can_cache_temporarily" and not (
            0 <= cache_age_seconds < self.maximum_cache_ttl_seconds
        ):
            return "DENY"
        if needs_attestation:
            if attestation is None:
                return "REQUIRE_ATTESTATION"
            if not attestation.covers(
                self,
                at,
                authenticated_principal_id=authenticated_principal_id,
                authorized_project_id=authorized_project_id,
                source_id=source_id,
                expected_text_hash=expected_text_hash,
            ):
                return "DENY"
        return "ALLOW"


@dataclass(frozen=True)
class LicenseAttestation:
    """Attestation that the license terms of one policy version were accepted."""

    attestation_id: UUID
    provider_policy_id: str
    provider_id: str
    policy_version: str
    attested_by: str
    attested_at: datetime
    tenant_id: str
    project_id: str
    source_id: str
    text_hash: str
    valid_until: datetime | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.attestation_id, "attestation_id")
        _require_text(
            self,
            "provider_policy_id",
            "provider_id",
            "policy_version",
            "attested_by",
            "tenant_id",
            "project_id",
            "source_id",
            "text_hash",
        )
        if not TEXT_HASH_PATTERN.fullmatch(self.text_hash):
            raise ValueError("text_hash must be a lowercase hexadecimal HMAC-SHA-256 digest")
        _require_aware(self.attested_at, "attested_at")
        if self.valid_until is not None:
            _require_aware(self.valid_until, "valid_until")
            if self.valid_until <= self.attested_at:
                raise ValueError("valid_until must be after attested_at")

    def covers(
        self,
        policy: ProviderPolicy,
        at: datetime,
        *,
        authenticated_principal_id: str | None = None,
        authorized_project_id: str | None = None,
        source_id: str | None = None,
        expected_text_hash: str | None = None,
    ) -> bool:
        """Match the policy and trusted request binding within the attestation window."""
        _require_aware(at, "at")
        return (
            (self.provider_policy_id, self.provider_id, self.policy_version)
            == (policy.provider_policy_id, policy.provider_id, policy.policy_version)
            and self.tenant_id == policy.tenant_id
            and self.attested_by == authenticated_principal_id
            and self.project_id == authorized_project_id
            and self.source_id == source_id
            and self.text_hash == expected_text_hash
            and self.attested_at <= at
            and (self.valid_until is None or at < self.valid_until)
        )
