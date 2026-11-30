"""GEO-2801: source policy catalog and Google v2 owner exception matrix."""

import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.catalog.domain.provider_policy import (
    CAPABILITIES,
    LicenseAttestation,
    ProviderPolicy,
)
from contexts.catalog.domain.source_policy_catalog import (
    SourcePolicyCatalog,
    SourcePolicyCategory,
)

AT = datetime(2026, 12, 1, tzinfo=UTC)
CATALOG = SourcePolicyCatalog.default()
MATRIX = (
    Path(__file__).resolve().parents[3]
    / "platform/geo-primitives/contracts/geo_2801_revisar_politicas_por_fonte.json"
)
_G = CATALOG.for_category(SourcePolicyCategory.GOOGLE_SATELLITE)
assert _G is not None
GOOGLE: ProviderPolicy = _G
TENANT = replace(GOOGLE, tenant_id="t1")
CTX: dict[str, Any] = {
    "authenticated_principal_id": "u1",
    "authorized_project_id": "p1",
    "source_id": "s1",
}


def attestation(policy: ProviderPolicy = GOOGLE, **over: object) -> LicenseAttestation:
    base = {
        "attestation_id": UUID("01930000-0000-7000-8000-000000009999"),
        "provider_policy_id": policy.provider_policy_id,
        "provider_id": policy.provider_id,
        "policy_version": policy.policy_version,
        "attested_by": "u1",
        "attested_at": datetime(2026, 11, 30, tzinfo=UTC),
        "tenant_id": "t1",
        "project_id": "p1",
        "source_id": "s1",
        "text_hash": "a" * 64,
        # GEO-0402: legacy (no terms binding) attestations never cover gated policies.
        "terms_id": "terms",
        "terms_version": 1,
        "accepted_capabilities": frozenset(CAPABILITIES),
    }
    base.update(over)
    return LicenseAttestation(**base)  # type: ignore[arg-type]


def test_lookup_every_category_with_stable_ids() -> None:
    ids = set()
    for category in SourcePolicyCategory:
        policy = CATALOG.for_category(category)
        assert policy is not None
        assert CATALOG.resolve(policy.provider_policy_id) is policy
        assert policy.default_decision == "DENY"
        ids.add(policy.provider_policy_id)
    assert len(ids) == len(SourcePolicyCategory)


@pytest.mark.parametrize("bad", [None, "", "nope", "provider-policy.google-satellite "])
def test_unknown_policy_id_is_deny(bad: str | None) -> None:
    assert CATALOG.resolve(bad) is None
    assert CATALOG.decide(bad, "can_view", AT) == "DENY"


def test_google_v2_flags() -> None:
    assert GOOGLE.policy_version == "v2"
    assert GOOGLE.owner_exception and GOOGLE.required_attestation
    assert GOOGLE.default_decision != "ALLOW"


def test_google_v2_matrix() -> None:
    def d(cap: str, **kw: Any) -> str:
        return TENANT.evaluate(cap, AT, **kw)

    assert d("can_view") == "ALLOW"
    assert d("can_cache_temporarily", cache_age_seconds=1) == "ALLOW"
    for cap in ("can_use_for_inference", "can_create_derivative"):
        assert d(cap) == "REQUIRE_ATTESTATION"
        assert d(cap, attestation=attestation(), expected_text_hash="a" * 64, **CTX) == "ALLOW"
        assert d(cap, attestation=attestation(attested_by="x"), **CTX) == "DENY"


@pytest.mark.parametrize(
    "cap", ["can_persist_source_pixels", "can_export_composite", "can_export_source_pixels"]
)
def test_denied_capabilities_stay_denied_even_with_attestation(cap: str) -> None:
    assert GOOGLE.evaluate(cap, AT) == "DENY"
    att = attestation()
    assert TENANT.evaluate(cap, AT, att, expected_text_hash="a" * 64, **CTX) == "DENY"


def test_cache_requires_short_ttl() -> None:
    ttl = GOOGLE.maximum_cache_ttl_seconds
    assert 0 < ttl <= 3600
    assert GOOGLE.evaluate("can_cache_temporarily", AT, cache_age_seconds=ttl) == "DENY"


def test_all_categories_use_v2_matrix() -> None:
    for category in SourcePolicyCategory:
        policy = CATALOG.for_category(category)
        assert policy is not None
        assert policy.owner_exception == (category is SourcePolicyCategory.GOOGLE_SATELLITE)
        assert policy.required_attestation
        assert policy.attestation_gated_capabilities == frozenset(
            {"can_use_for_inference", "can_create_derivative"}
        )
        scoped = replace(policy, tenant_id="t1")
        assert policy.evaluate("can_view", AT) == "ALLOW"
        assert policy.evaluate("can_cache_temporarily", AT, cache_age_seconds=1) == "ALLOW"
        for cap in ("can_use_for_inference", "can_create_derivative"):
            assert policy.evaluate(cap, AT) == "REQUIRE_ATTESTATION"
            att = attestation(policy)
            assert scoped.evaluate(cap, AT, att, expected_text_hash="a" * 64, **CTX) == "ALLOW"
        persistence = (
            "ALLOW"
            if category
            in (SourcePolicyCategory.USER_OWNED_SOURCE, SourcePolicyCategory.LOCAL_MOSAIC)
            else "DENY"
        )
        assert policy.evaluate("can_persist_source_pixels", AT) == persistence
        for cap in (
            "can_export_composite",
            "can_export_source_pixels",
        ):
            assert policy.evaluate(cap, AT) == "DENY"
            att = attestation(policy)
            assert scoped.evaluate(cap, AT, att, expected_text_hash="a" * 64, **CTX) == "DENY"


def test_policy_without_gated_field_keeps_legacy_behavior() -> None:
    legacy = replace(GOOGLE, attestation_gated_capabilities=None, owner_exception=False)
    assert legacy.evaluate("can_view", AT) == "REQUIRE_ATTESTATION"
    assert legacy.evaluate("can_use_for_inference", AT) == "REQUIRE_ATTESTATION"


def test_published_matrix_matches_every_catalog_policy() -> None:
    matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    assert set(matrix["categories"]) == set(SourcePolicyCategory)
    for category, policy in CATALOG.entries:
        row = matrix["categories"][category]
        assert row["provider_policy_id"] == policy.provider_policy_id
        assert row["policy_version"] == policy.policy_version
        assert row["owner_exception"] == policy.owner_exception
        assert policy.default_decision == matrix["default_decision"]
        assert policy.effective_from == datetime.fromisoformat(matrix["effective_from"])
        assert policy.maximum_cache_ttl_seconds == matrix["maximum_cache_ttl_seconds"]
        expected = {
            **matrix["shared_decisions_without_attestation"],
            "can_persist_source_pixels": row["can_persist_source_pixels"],
        }
        assert expected == {
            capability: policy.evaluate(capability, AT) for capability in CAPABILITIES
        }


def test_gated_capabilities_must_be_known() -> None:
    with pytest.raises(ValueError):
        replace(GOOGLE, attestation_gated_capabilities=frozenset({"bogus"}))


def test_owner_exception_invariants() -> None:
    with pytest.raises(ValueError):
        replace(GOOGLE, required_attestation=False)
    with pytest.raises(ValueError):
        replace(GOOGLE, default_decision="ALLOW")
    assert replace(GOOGLE, owner_exception=False, required_attestation=False)


def test_catalog_is_frozen() -> None:
    with pytest.raises(AttributeError):
        CATALOG.entries = ()  # type: ignore[misc]
