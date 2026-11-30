"""GEO-0402: attestation terms binding, capability gating and EPSG:4326 bbox (domain only)."""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from contexts.catalog.domain.provider_policy import (
    CAPABILITIES,
    BoundingPolygon,
    LicenseAttestation,
    ProviderPolicy,
)

pytestmark = pytest.mark.unit

T0 = datetime(2026, 1, 1, tzinfo=UTC)
NOW = datetime(2026, 6, 1, tzinfo=UTC)
HASH = "a" * 64
SQUARE = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.0, 0.0))


def uuid7() -> UUID:
    raw = bytearray(uuid4().bytes)
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def policy(**overrides: object) -> ProviderPolicy:
    base: dict[str, object] = {
        "artifact_id": uuid7(),
        "provider_policy_id": "pp",
        "provider_id": "prov",
        "policy_version": "1",
        "effective_from": T0,
        "can_view": True,
        "can_cache_temporarily": False,
        "can_persist_source_pixels": True,
        "can_use_for_inference": True,
        "can_create_derivative": False,
        "can_export_composite": False,
        "can_export_source_pixels": False,
        "maximum_cache_ttl_seconds": 0,
        "required_attestation": True,
        "tenant_id": "t1",
        "attestation_gated_capabilities": frozenset(
            {"can_persist_source_pixels", "can_use_for_inference"}
        ),
    }
    base.update(overrides)
    return ProviderPolicy(**base)  # type: ignore[arg-type]


def attestation(**overrides: object) -> LicenseAttestation:
    base: dict[str, object] = {
        "attestation_id": uuid7(),
        "provider_policy_id": "pp",
        "provider_id": "prov",
        "policy_version": "1",
        "attested_by": "u1",
        "attested_at": T0,
        "tenant_id": "t1",
        "project_id": "proj",
        "source_id": "src",
        "text_hash": HASH,
        "terms_id": "terms",
        "terms_version": 1,
        "accepted_capabilities": frozenset({"can_persist_source_pixels"}),
    }
    base.update(overrides)
    return LicenseAttestation(**base)  # type: ignore[arg-type]


def decide(p: ProviderPolicy, a: LicenseAttestation | None, capability: str) -> str:
    return p.evaluate(
        capability,
        NOW,
        a,
        authenticated_principal_id="u1",
        authorized_project_id="proj",
        source_id="src",
        expected_text_hash=HASH,
    )


def test_gated_capability_needs_accepted_and_gated() -> None:
    p, a = policy(), attestation()
    assert decide(p, a, "can_persist_source_pixels") == "ALLOW"
    # gated but not accepted
    assert decide(p, a, "can_use_for_inference") == "DENY"
    # accepted but not gated: flag decides, attestation not needed
    other = attestation(accepted_capabilities=frozenset({"can_view"}))
    assert decide(p, other, "can_view") == "ALLOW"
    assert decide(p, other, "can_persist_source_pixels") == "DENY"
    assert decide(p, None, "can_persist_source_pixels") == "REQUIRE_ATTESTATION"


def test_legacy_attestation_does_not_cover_gated_policy() -> None:
    legacy = attestation(terms_id=None, terms_version=None, accepted_capabilities=None)
    assert decide(policy(), legacy, "can_persist_source_pixels") == "DENY"
    assert not legacy.covers(policy(), NOW, capability=None)


def test_legacy_policy_keeps_behaviour() -> None:
    p = policy(attestation_gated_capabilities=None)
    legacy = attestation(terms_id=None, terms_version=None, accepted_capabilities=None)
    assert decide(p, legacy, "can_persist_source_pixels") == "ALLOW"
    assert decide(p, attestation(), "can_use_for_inference") == "ALLOW"


def test_acceptance_never_widens_policy() -> None:
    p = policy(can_persist_source_pixels=False)
    assert decide(p, attestation(), "can_persist_source_pixels") == "DENY"


@pytest.mark.parametrize(
    "caps", [frozenset(), frozenset({"can_fly"}), {"can_view"}, frozenset({"can_view", 1})]
)
def test_accepted_capabilities_must_be_non_empty_known(caps: object) -> None:
    with pytest.raises(ValueError, match="accepted_capabilities"):
        attestation(accepted_capabilities=caps)


def test_terms_columns_go_together() -> None:
    with pytest.raises(ValueError, match="go together"):
        attestation(terms_id=None)
    with pytest.raises(ValueError, match="terms_version"):
        attestation(terms_version=0)
    with pytest.raises(ValueError, match="bbox requires"):
        attestation(terms_id=None, terms_version=None, accepted_capabilities=None, bbox=bbox())


def test_text_hash_message_is_sha256() -> None:
    with pytest.raises(ValueError, match="hexadecimal SHA-256 digest") as err:
        attestation(text_hash="A" * 64)
    assert "HMAC" not in str(err.value)


def bbox() -> BoundingPolygon:
    return BoundingPolygon(SQUARE)


def test_bbox_roundtrip_and_none_means_whole_project() -> None:
    assert attestation().bbox is None
    b = bbox()
    assert BoundingPolygon.from_ewkt(b.to_ewkt()) == b
    assert attestation(bbox=b).bbox == b
    assert replace(attestation(), bbox=b).bbox == b


@pytest.mark.parametrize(
    "ring",
    [
        ((0.0, 0.0), (1.0, 1.0), (0.0, 0.0)),  # too few points
        ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),  # not closed
        ((0.0, 0.0), (1.0, 1.0), (1.0, 0.0), (0.0, 1.0), (0.0, 0.0)),  # bow-tie
        ((0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (0.0, 0.0)),  # zero area
        ((0.0, 0.0), (200.0, 0.0), (200.0, 1.0), (0.0, 0.0)),  # outside lon range
        ((0.0, 0.0), (1.0, 0.0), (float("nan"), 1.0), (0.0, 0.0)),
    ],
)
def test_invalid_bbox_rejected(ring: tuple[tuple[float, float], ...]) -> None:
    with pytest.raises(ValueError):
        BoundingPolygon(ring)


def test_bbox_other_srid_rejected() -> None:
    with pytest.raises(ValueError, match="EPSG:4326"):
        BoundingPolygon(SQUARE, srid=3857)
    with pytest.raises(ValueError, match="EPSG:4326"):
        BoundingPolygon.from_ewkt("SRID=3857;POLYGON((0 0, 1 0, 1 1, 0 0))")
    with pytest.raises(ValueError, match="BoundingPolygon"):
        attestation(bbox="SRID=4326;POLYGON((0 0, 1 0, 1 1, 0 0))")


def test_capabilities_constant_is_the_shared_seven() -> None:
    assert len(CAPABILITIES) == 7
