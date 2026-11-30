"""Immutable catalog of default ProviderPolicy per source category (stdlib only).

Reuses the single ProviderPolicy model (ADR-085). Unknown ids resolve to ``None`` (DENY).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID

from contexts.catalog.domain.provider_policy import ProviderPolicy

_EFFECTIVE = datetime(2026, 11, 30, tzinfo=UTC)
_SHORT_TTL = 300
_GATED = frozenset({"can_use_for_inference", "can_create_derivative"})


class SourcePolicyCategory(StrEnum):
    GOOGLE_SATELLITE = "GOOGLE_SATELLITE"
    CUSTOM_TILE_SERVICE = "CUSTOM_TILE_SERVICE"
    LOCAL_MOSAIC = "LOCAL_MOSAIC"
    PUBLIC_SOURCE = "PUBLIC_SOURCE"
    USER_OWNED_SOURCE = "USER_OWNED_SOURCE"


def _google_v2() -> ProviderPolicy:
    return ProviderPolicy(
        artifact_id=UUID("01930000-0000-7000-8000-000000002801"),
        provider_policy_id="provider-policy.google-satellite",
        provider_id="google-satellite",
        policy_version="v2",
        effective_from=_EFFECTIVE,
        can_view=True,
        can_cache_temporarily=True,
        can_persist_source_pixels=False,
        can_use_for_inference=True,
        can_create_derivative=True,
        can_export_composite=False,
        can_export_source_pixels=False,
        maximum_cache_ttl_seconds=_SHORT_TTL,
        required_attestation=True,
        owner_exception=True,
        attestation_gated_capabilities=_GATED,
    )


def _baseline(n: int, category: SourcePolicyCategory) -> ProviderPolicy:
    return ProviderPolicy(
        artifact_id=UUID(f"01930000-0000-7000-8000-00000000280{n}"),
        provider_policy_id=f"provider-policy.{category.value.lower().replace('_', '-')}",
        provider_id=category.value.lower().replace("_", "-"),
        policy_version="v1",
        effective_from=_EFFECTIVE,
        can_view=True,
        can_cache_temporarily=True,
        can_persist_source_pixels=category
        in (SourcePolicyCategory.USER_OWNED_SOURCE, SourcePolicyCategory.LOCAL_MOSAIC),
        can_use_for_inference=True,
        can_create_derivative=True,
        can_export_composite=False,
        can_export_source_pixels=False,
        maximum_cache_ttl_seconds=_SHORT_TTL,
        required_attestation=True,
        default_decision="DENY",
        attestation_gated_capabilities=_GATED,
    )


def _build() -> tuple[tuple[SourcePolicyCategory, ProviderPolicy], ...]:
    rest = [c for c in SourcePolicyCategory if c is not SourcePolicyCategory.GOOGLE_SATELLITE]
    return (
        (SourcePolicyCategory.GOOGLE_SATELLITE, _google_v2()),
        *((c, _baseline(i + 2, c)) for i, c in enumerate(rest)),
    )


@dataclass(frozen=True)
class SourcePolicyCatalog:
    entries: tuple[tuple[SourcePolicyCategory, ProviderPolicy], ...]

    @classmethod
    def default(cls) -> SourcePolicyCatalog:
        return cls(_build())

    def for_category(self, category: SourcePolicyCategory) -> ProviderPolicy | None:
        for cat, policy in self.entries:
            if cat == category:
                return policy
        return None

    def resolve(self, provider_policy_id: str | None) -> ProviderPolicy | None:
        """Fail-closed lookup: unknown/invalid id → None (callers must treat as DENY)."""
        for _, policy in self.entries:
            if policy.provider_policy_id == provider_policy_id:
                return policy
        return None

    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **kwargs: object
    ) -> str:
        policy = self.resolve(provider_policy_id)
        if policy is None:
            return "DENY"
        return policy.evaluate(capability, at, **kwargs)  # type: ignore[arg-type]
