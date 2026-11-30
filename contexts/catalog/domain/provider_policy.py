"""Catalog-owned immutable Provider Policy values (the single ProviderPolicy model).

Construct only after validating the policy against the shared provider-policy schema
and authorizing the caller. These value objects do not run workflows, store or sign.
"""

from __future__ import annotations

import math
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


@dataclass(frozen=True)
class BoundingPolygon:
    """Closed simple polygon ring in EPSG:4326 (lon, lat); no other SRID is representable."""

    ring: tuple[tuple[float, float], ...]
    srid: int = 4326

    def __post_init__(self) -> None:
        if isinstance(self.srid, bool) or self.srid != 4326:
            raise ValueError("bbox must use EPSG:4326")
        ring = self.ring
        if not isinstance(ring, tuple) or len(ring) < 4 or ring[0] != ring[-1]:
            raise ValueError("bbox must be a closed ring of at least 4 points")
        for point in ring:
            if not isinstance(point, tuple) or len(point) != 2:
                raise ValueError("bbox points must be (lon, lat)")
            lon, lat = point
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in point):
                raise ValueError("bbox coordinates must be numbers")
            if not (math.isfinite(lon) and math.isfinite(lat)):
                raise ValueError("bbox coordinates must be finite")
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                raise ValueError("bbox coordinates outside EPSG:4326 range")
        area2 = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:], strict=False))
        if area2 == 0 or _self_intersects(ring):
            raise ValueError("bbox must be a valid (simple, non-degenerate) polygon")

    def to_ewkt(self) -> str:
        coords = ", ".join(f"{float(x)!r} {float(y)!r}" for x, y in self.ring)
        return f"SRID=4326;POLYGON(({coords}))"

    @classmethod
    def from_ewkt(cls, text: str) -> BoundingPolygon:
        match = _EWKT.fullmatch(text.strip())
        if match is None:
            raise ValueError("bbox must be an EPSG:4326 POLYGON")
        pairs = tuple(
            (float(a), float(b)) for a, b in (pair.split() for pair in match.group(1).split(","))
        )
        return cls(pairs)


_EWKT = re.compile(r"SRID=4326;POLYGON\(\(([^()]*)\)\)")


def _orient(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on_segment(a: tuple[float, float], b: tuple[float, float], p: tuple[float, float]) -> bool:
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def _segments_touch(
    a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], d: tuple[float, float]
) -> bool:
    o1, o2, o3, o4 = _orient(a, b, c), _orient(a, b, d), _orient(c, d, a), _orient(c, d, b)
    if (o1 > 0) != (o2 > 0) and o1 != 0 and o2 != 0 and (o3 > 0) != (o4 > 0) and o3 and o4:
        return True
    return (
        (o1 == 0 and _on_segment(a, b, c))
        or (o2 == 0 and _on_segment(a, b, d))
        or (o3 == 0 and _on_segment(c, d, a))
        or (o4 == 0 and _on_segment(c, d, b))
    )


def _self_intersects(ring: tuple[tuple[float, float], ...]) -> bool:
    edges = list(zip(ring, ring[1:], strict=False))
    count = len(edges)
    for i in range(count):
        for j in range(i + 1, count):
            adjacent = j == i + 1 or (i == 0 and j == count - 1)
            if adjacent:
                # Adjacent edges may only share their common vertex (reject overlap/spikes).
                a, b = edges[i]
                c, d = edges[j]
                shared = b if j == i + 1 else a
                other_i = a if shared == b else b
                other_j = d if j == i + 1 else c
                if _orient(other_i, shared, other_j) == 0 and not _on_segment(
                    other_i, other_j, shared
                ):
                    return True
                continue
            if _segments_touch(*edges[i], *edges[j]):
                return True
    return False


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
                capability=capability,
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
    # Terms binding (GEO-0402). None/None/None only for legacy attestations; the legacy form
    # never covers a policy that declares attestation_gated_capabilities.
    terms_id: str | None = None
    terms_version: int | None = None
    accepted_capabilities: frozenset[str] | None = None
    bbox: BoundingPolygon | None = None  # None = whole project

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
            raise ValueError("text_hash must be a lowercase hexadecimal SHA-256 digest")
        _require_aware(self.attested_at, "attested_at")
        if self.valid_until is not None:
            _require_aware(self.valid_until, "valid_until")
            if self.valid_until <= self.attested_at:
                raise ValueError("valid_until must be after attested_at")
        terms = (self.terms_id, self.terms_version, self.accepted_capabilities)
        if any(v is None for v in terms) and any(v is not None for v in terms):
            raise ValueError("terms_id, terms_version and accepted_capabilities go together")
        if self.accepted_capabilities is not None:
            _require_text(self, "terms_id")
            version = self.terms_version
            if isinstance(version, bool) or not isinstance(version, int) or version < 1:
                raise ValueError("terms_version must be a positive integer")
            caps = self.accepted_capabilities
            if (
                not isinstance(caps, frozenset)
                or not caps
                or not all(isinstance(c, str) and c in CAPABILITIES for c in caps)
            ):
                raise ValueError("accepted_capabilities must be a non-empty subset of CAPABILITIES")
        elif self.bbox is not None:
            raise ValueError("bbox requires the terms binding")
        if self.bbox is not None and not isinstance(self.bbox, BoundingPolygon):
            raise ValueError("bbox must be a BoundingPolygon (EPSG:4326)")

    def covers(
        self,
        policy: ProviderPolicy,
        at: datetime,
        *,
        authenticated_principal_id: str | None = None,
        authorized_project_id: str | None = None,
        source_id: str | None = None,
        expected_text_hash: str | None = None,
        capability: str | None = None,
    ) -> bool:
        """Match the policy and trusted request binding within the attestation window.

        A policy with ``attestation_gated_capabilities`` is covered only for a capability that
        is both accepted here and gated there; legacy attestations never cover it.
        """
        _require_aware(at, "at")
        gated = policy.attestation_gated_capabilities
        if gated is not None and (
            self.accepted_capabilities is None
            or capability is None
            or capability not in self.accepted_capabilities
            or capability not in gated
        ):
            return False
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
