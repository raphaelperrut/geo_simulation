"""FOUND-0032 conformance: shared provider-policy v1 capabilities and Catalog bindings."""

import copy
import hmac
import json
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator

from contexts.catalog.adapters.geo_0102_modelar_datasource_e_providerpolicy import (
    InMemoryCatalogRepository,
)
from contexts.catalog.adapters.provider_policy import (
    CONTRACT_NAME,
    provider_policy_validator,
    validate_persistence_record,
)
from contexts.catalog.application.geo_0102_modelar_datasource_e_providerpolicy import CatalogService
from contexts.catalog.domain.data_source import (
    WEB_MERCATOR_HALF_WORLD,
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    PolicyViolationError,
    Scope,
    SourceKind,
)
from contexts.catalog.domain.provider_policy import (
    CAPABILITIES,
    DECISIONS,
    LicenseAttestation,
    ProviderPolicy,
)

pytestmark = pytest.mark.geo
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
SCHEMA = json.loads((PUBLIC / "schemas/provider-policy.schema.json").read_text())
CONTRACT = json.loads((PUBLIC / CONTRACT_NAME).read_text())
VALIDATOR = provider_policy_validator()
ATTESTATION_CONTRACT = PUBLIC / "geo_0103_modelar_licenseattestation_persistence.json"
TERMS_HASH = hmac.digest(b"synthetic tenant key", b"terms v1", "sha256").hex()


def fixture() -> dict[str, Any]:
    result: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0032.json").read_text())
    return result


def policy_from(record: dict[str, Any]) -> ProviderPolicy:
    p = record["provider_policy"]
    return ProviderPolicy(
        artifact_id=UUID(record["artifact"]["artifact_id"]),
        provider_policy_id=p["provider_policy_id"],
        provider_id=p["provider_id"],
        policy_version=p["policy_version"],
        effective_from=datetime.fromisoformat(p["effective_from"]),
        maximum_cache_ttl_seconds=p["maximum_cache_ttl_seconds"],
        required_attestation=p["required_attestation"],
        default_decision=p["default_decision"],
        tenant_id=record["tenant_id"],
        **p["capabilities"],
    )


def test_contract_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    VALIDATOR.validate(fixture())
    validate_persistence_record(fixture())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0032.json").read_text())
    assert len(list(VALIDATOR.iter_errors(invalid))) >= 4
    assert CONTRACT["properties"]["provider_policy"] == {"$ref": SCHEMA["$id"]}
    assert CONTRACT["properties"]["schema_version"] == {"const": "1.0.0"}
    assert "$defs" not in CONTRACT and "capabilities" not in CONTRACT["properties"]
    projected = PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME
    assert projected.read_bytes() == (PUBLIC / CONTRACT_NAME).read_bytes()
    assert (PUBLIC / "schemas/provider-policy.schema.json").read_bytes() == (
        PUBLIC.parents[2] / "05-contracts/schemas/provider-policy.schema.json"
    ).read_bytes()


def test_capabilities_are_the_shared_seven() -> None:
    declared = SCHEMA["properties"]["capabilities"]["properties"]
    assert set(declared) == set(CAPABILITIES) and len(CAPABILITIES) == 7
    assert set(SCHEMA["properties"]["capabilities"]["required"]) == set(CAPABILITIES)
    assert set(SCHEMA["properties"]["default_decision"]["enum"]) == DECISIONS


@pytest.mark.parametrize("capability", CAPABILITIES)
def test_each_capability_is_boolean_and_required(capability: str) -> None:
    data = fixture()
    data["provider_policy"]["capabilities"][capability] = "true"
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    del data["provider_policy"]["capabilities"][capability]
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    data["provider_policy"]["capabilities"][capability] = True
    VALIDATOR.validate(data)


def test_cache_ttl_attestation_and_decisions() -> None:
    for ttl in (-1, 1.5, "60"):
        data = fixture()
        data["provider_policy"]["maximum_cache_ttl_seconds"] = ttl
        assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    data["provider_policy"]["required_attestation"] = "true"
    assert list(VALIDATOR.iter_errors(data))
    for decision in DECISIONS:
        data = fixture()
        data["provider_policy"]["default_decision"] = decision
        VALIDATOR.validate(data)
    data["provider_policy"]["default_decision"] = "MAYBE"
    assert list(VALIDATOR.iter_errors(data))


def test_google_satellite_baseline_is_visual_only() -> None:
    record = fixture()
    p = record["provider_policy"]
    assert p["provider_id"] == "google-satellite"
    assert p["capabilities"]["can_view"] is True
    assert [k for k, v in p["capabilities"].items() if v] == ["can_view"]
    assert p["maximum_cache_ttl_seconds"] == 0
    assert p["required_attestation"] is True and p["default_decision"] == "DENY"
    policy = policy_from(record)
    assert policy.is_visual_only
    assert not replace(policy, can_use_for_inference=True).is_visual_only
    assert not replace(policy, can_view=False).is_visual_only


def test_frozen_domain_invariants() -> None:
    policy = policy_from(fixture())
    policy.require_scope(None)
    with pytest.raises(FrozenInstanceError):
        policy.can_view = False  # type: ignore[misc]
    with pytest.raises(ValueError, match="scope"):
        policy.require_scope("tenant_a")
    changes: dict[str, Any]
    for changes in (
        {"artifact_id": UUID(int=1)},
        {"effective_from": datetime(2026, 1, 1)},
        {"effective_until": policy.effective_from - timedelta(days=1)},
        {"can_export_source_pixels": 1},
        {"maximum_cache_ttl_seconds": -1},
        {"maximum_cache_ttl_seconds": True},
        {"default_decision": "MAYBE"},
        {"required_attestation": "yes"},
        {"provider_id": " "},
        {"tenant_id": ""},
    ):
        with pytest.raises(ValueError):
            replace(policy, **changes)


@pytest.fixture
def attestation_context() -> tuple[DataSource, ProviderPolicy, LicenseAttestation]:
    record = fixture()
    policy = replace(policy_from(record), tenant_id="tenant-a")
    half = WEB_MERCATOR_HALF_WORLD
    spec = GeoSpec(
        3857,
        Affine(2 * half / 256, 0, -half, 0, -2 * half / 256, half),
        Bounds(-half, -half, half, half),
        NoData(NoDataMode.ALPHA),
    )
    source = DataSource(
        Scope("tenant-a", "org-a"),
        "src-1",
        "principal-1",
        SourceKind.GOOGLE_SATELLITE,
        "opaque://google",
        policy.provider_policy_id,
        spec,
        UUID(record["data_source"]["data_source_id"]),
        "google-satellite",
        TERMS_HASH,
    )
    a = record["license_attestation"]
    attestation = LicenseAttestation(
        attestation_id=UUID(a["attestation_id"]),
        provider_policy_id=a["provider_policy_id"],
        provider_id=a["provider_id"],
        policy_version=a["policy_version"],
        attested_by=a["attested_by"],
        attested_at=datetime.fromisoformat(a["attested_at"]),
        tenant_id=source.tenant_id,
        project_id="project-1",
        source_id=source.source_id,
        text_hash=TERMS_HASH,
    )
    return source, policy, attestation


def test_data_source_and_attestation(
    attestation_context: tuple[DataSource, ProviderPolicy, LicenseAttestation],
) -> None:
    source, policy, attestation = attestation_context
    with pytest.raises(ValueError):
        replace(source, data_source_id=UUID(int=2))
    with pytest.raises(ValueError):
        replace(source, provider_id="")
    with pytest.raises(ValueError):
        replace(attestation, attested_at=datetime(2026, 1, 1))
    with pytest.raises(ValueError):
        replace(attestation, valid_until=attestation.attested_at)
    with pytest.raises(ValueError):
        replace(attestation, attestation_id=UUID(int=3))
    with pytest.raises(ValueError):
        attestation.covers(policy, datetime(2026, 1, 1))
    invalid_bindings: tuple[dict[str, Any], ...] = (
        {"tenant_id": " "},
        {"attested_by": ""},
        {"project_id": " "},
        {"source_id": ""},
        {"text_hash": "f" * 32},
        {"text_hash": "G" * 64},
    )
    for fields in invalid_bindings:
        with pytest.raises(ValueError):
            replace(attestation, **fields)


@pytest.mark.integration_database
@pytest.mark.parametrize(
    "mismatch",
    [
        None,
        "missing",
        "expired",
        "future",
        "tenant_id",
        "provider_id",
        "provider_policy_id",
        "policy_version",
        "attested_by",
        "project_id",
        "source_id",
        "text_hash",
        "untrusted_hash",
        "missing_principal",
        "missing_project",
        "replaced_source",
    ],
)
def test_license_acceptance_uses_authorized_scope_and_registered_terms(
    attestation_context: tuple[DataSource, ProviderPolicy, LicenseAttestation],
    mismatch: str | None,
) -> None:
    source, policy, attestation = attestation_context
    repo = InMemoryCatalogRepository()
    repo.save_policy(source.scope, policy)
    repo.save_source(source.scope, source)
    service = CatalogService(repo)
    request_source = replace(source, license_text_hash=None)
    at = attestation.attested_at + timedelta(hours=1)
    candidate: LicenseAttestation | None = attestation
    principal: str | None = attestation.attested_by
    project: str | None = attestation.project_id
    if mismatch == "missing":
        candidate = None
    elif mismatch == "missing_principal":
        principal = None
    elif mismatch == "missing_project":
        project = None
    elif mismatch == "expired":
        candidate = replace(attestation, valid_until=at)
    elif mismatch == "future":
        candidate = replace(attestation, attested_at=at + timedelta(seconds=1))
    elif mismatch == "untrusted_hash":
        request_source = replace(source, license_text_hash="b" * 64)
        candidate = replace(attestation, text_hash="b" * 64)
    elif mismatch == "replaced_source":
        request_source = replace(source, data_source_id=attestation.attestation_id)
    elif mismatch is not None:
        changed_binding: dict[str, Any] = {mismatch: "c" * 64}
        candidate = replace(attestation, **changed_binding)
    caller = {"authenticated_principal_id": principal, "authorized_project_id": project}
    if mismatch is None:
        assert (
            service.register_source(source.scope, request_source, at, candidate, **caller) == source
        )
    else:
        with pytest.raises(PolicyViolationError):
            service.register_source(source.scope, request_source, at, candidate, **caller)
    assert repo.get_source(source.scope, source.source_id) == source


@pytest.mark.integration_database
def test_license_acceptance_never_extends_cache_ttl_or_policy_permissions(
    attestation_context: tuple[DataSource, ProviderPolicy, LicenseAttestation],
) -> None:
    source, policy, attestation = attestation_context
    policy = replace(policy, can_cache_temporarily=True, maximum_cache_ttl_seconds=60)
    at = attestation.attested_at + timedelta(seconds=60)
    binding: dict[str, Any] = {
        "authenticated_principal_id": attestation.attested_by,
        "authorized_project_id": attestation.project_id,
        "source_id": source.source_id,
        "expected_text_hash": source.license_text_hash,
    }
    assert (
        policy.evaluate("can_cache_temporarily", at, attestation, cache_age_seconds=59, **binding)
        == "ALLOW"
    )
    for age in (60, 61):
        assert (
            policy.evaluate(
                "can_cache_temporarily", at, attestation, cache_age_seconds=age, **binding
            )
            == "DENY"
        )
    assert policy.evaluate("can_persist_source_pixels", at, attestation, **binding) == "DENY"
    expired = replace(attestation, valid_until=at)
    assert policy.evaluate("can_view", at, expired, **binding) == "DENY"
    assert policy.evaluate("can_view", at, None, **binding) == "REQUIRE_ATTESTATION"


@pytest.mark.integration_database
def test_license_acceptance_audit_record_and_versioned_outbox_payload(
    attestation_context: tuple[DataSource, ProviderPolicy, LicenseAttestation],
) -> None:
    _, _, attestation = attestation_context
    with pytest.raises(FrozenInstanceError):
        attestation.attested_at += timedelta(seconds=1)  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        attestation.source_id = "other-source"  # type: ignore[misc]
    contract = json.loads(ATTESTATION_CONTRACT.read_text())
    Draft202012Validator.check_schema(contract)
    validator = Draft202012Validator(contract, format_checker=Draft202012Validator.FORMAT_CHECKER)
    event_validator = validator.evolve(
        schema={**contract, "$ref": "#/$defs/LicenseAttestationCreated"}
    )
    renewed = replace(
        attestation,
        attestation_id=UUID(int=attestation.attestation_id.int + 1),
        attested_at=attestation.attested_at + timedelta(seconds=1),
    )
    for accepted in (attestation, renewed):
        row = asdict(accepted)
        # ADR-085: terms binding fields are domain-only, absent from the public contract.
        for domain_only in ("terms_id", "terms_version", "accepted_capabilities", "bbox"):
            row.pop(domain_only)
        row.update(
            attestation_id=str(accepted.attestation_id),
            attested_at=accepted.attested_at.isoformat(),
        )
        validator.validate(row)
        event = {
            "event_type": "LicenseAttestationCreated",
            "schema_version": "1.0.0",
            "payload": row,
        }
        event_validator.validate(event)
        assert list(
            event_validator.iter_errors({**event, "payload": {**row, "terms_text": "cleartext"}})
        )
        assert list(validator.iter_errors({**row, "attested_at": "2026-07-15T18:30:00"}))
    assert renewed.attestation_id.int > attestation.attestation_id.int
    assert renewed.attested_at > attestation.attested_at


@pytest.mark.parametrize(
    "field", ["schema_version", "provider_policy", "artifact", "lineage", "outbox"]
)
def test_missing_binding(field: str) -> None:
    data = fixture()
    del data[field]
    assert list(VALIDATOR.iter_errors(data))


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [
        ("artifact", "artifact_type", "PROMPT_BUNDLE"),
        ("artifact", "artifact_id", "00000000-0000-4000-8000-000000000000"),
        ("outbox", "event_type", "ProviderPolicyDeleted"),
        ("outbox", "unexpected", True),
        ("lineage", "source_request_id", ""),
        ("license_attestation", "attested_at", "not-a-date"),
        ("data_source", "data_source_id", "nope"),
    ],
)
def test_invalid_binding_values(section: str, key: str, value: object) -> None:
    data = fixture()
    data[section][key] = value
    assert list(VALIDATOR.iter_errors(data))


def test_shared_schema_rules_apply_through_ref() -> None:
    data = fixture()
    data["provider_policy"]["extra"] = 1
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    data["schema_version"] = "2.0.0"
    assert list(VALIDATOR.iter_errors(data))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["outbox"].update(provider_policy_id="pp_other_00001"),
        lambda d: d["outbox"].update(provider_id="other-provider"),
        lambda d: d["outbox"].update(policy_version="1999-01-01"),
        lambda d: d["license_attestation"].update(policy_version="1999-01-01"),
        lambda d: d["license_attestation"].update(provider_id="other-provider"),
        lambda d: d["data_source"].update(provider_id="other-provider"),
    ],
)
def test_binding_equality_is_enforced(mutate: Any) -> None:
    data = copy.deepcopy(fixture())
    mutate(data)
    with pytest.raises(ValueError, match="differs"):
        validate_persistence_record(data)


def test_tenant_is_optional_and_nullable() -> None:
    data = fixture()
    data["tenant_id"] = "tenant_acme_001"
    VALIDATOR.validate(data)
    del data["tenant_id"]
    VALIDATOR.validate(data)
    data["tenant_id"] = ""
    assert list(VALIDATOR.iter_errors(data))
