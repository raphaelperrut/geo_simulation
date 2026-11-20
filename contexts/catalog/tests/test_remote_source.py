"""FOUND-0033 conformance: shared remote-source v1 SSRF controls and Catalog bindings."""

import copy
import json
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.catalog.adapters.remote_source import (
    CONTRACT_NAME,
    remote_source_validator,
    validate_persistence_record,
)
from contexts.catalog.domain.remote_source import (
    SCHEMES,
    SOURCE_TYPES,
    NetworkControls,
    RemoteSource,
    SourceDescriptor,
)

pytestmark = [pytest.mark.geo, pytest.mark.contract_api]
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
SCHEMA = json.loads((PUBLIC / "schemas/remote-source.schema.json").read_text())
CONTRACT = json.loads((PUBLIC / CONTRACT_NAME).read_text())
VALIDATOR = remote_source_validator()
GUARDS = (
    "block_private_ip",
    "block_loopback",
    "dns_rebinding_protection",
    "revalidate_redirects",
    "sanitize_headers",
)


def fixture() -> dict[str, Any]:
    result: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0033.json").read_text())
    return result


def controls_from(record: dict[str, Any]) -> NetworkControls:
    c = record["remote_source"]["network_controls"]
    return NetworkControls(
        **{k: c[k] for k in (*GUARDS, "maximum_redirects", "timeout_seconds")},
        maximum_response_bytes=c["maximum_response_bytes"],
        allowed_schemes=frozenset(c["allowed_schemes"]),
        egress_proxy_required=c["egress_proxy_required"],
    )


def source_from(record: dict[str, Any]) -> RemoteSource:
    s = record["remote_source"]
    return RemoteSource(
        artifact_id=UUID(record["artifact"]["artifact_id"]),
        remote_source_id=s["remote_source_id"],
        tenant_id=s["tenant_id"],
        organization_id=s["organization_id"],
        descriptor=SourceDescriptor(url=s["url"], source_type=s["source_type"]),
        provider_policy_id=record["license_attestation"]["provider_policy_id"],
        policy_snapshot_id=s["policy_snapshot_id"],
        network_controls=controls_from(record),
    )


def test_contract_and_examples() -> None:
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator.check_schema(CONTRACT)
    VALIDATOR.validate(fixture())
    validate_persistence_record(fixture())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0033.json").read_text())
    assert len(list(VALIDATOR.iter_errors(invalid))) >= 2
    assert CONTRACT["properties"]["remote_source"] == {"$ref": SCHEMA["$id"]}
    assert CONTRACT["properties"]["schema_version"] == {"const": "1.0.0"}
    assert CONTRACT["additionalProperties"] is False
    assert "$defs" not in CONTRACT and "network_controls" not in CONTRACT["properties"]
    projected = PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME
    assert projected.read_bytes() == (PUBLIC / CONTRACT_NAME).read_bytes()
    assert (PUBLIC / "schemas/remote-source.schema.json").read_bytes() == (
        PUBLIC.parents[2] / "05-contracts/schemas/remote-source.schema.json"
    ).read_bytes()


@pytest.mark.parametrize("guard", GUARDS)
def test_ssrf_guards_cannot_be_disabled(guard: str) -> None:
    data = fixture()
    data["remote_source"]["network_controls"][guard] = False
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    del data["remote_source"]["network_controls"][guard]
    assert list(VALIDATOR.iter_errors(data))
    with pytest.raises(ValueError):
        replace(controls_from(fixture()), **{guard: False})  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("maximum_redirects", 6),
        ("maximum_redirects", -1),
        ("timeout_seconds", 0),
        ("timeout_seconds", 121),
        ("maximum_response_bytes", 0),
        ("allowed_schemes", []),
        ("allowed_schemes", ["ftp"]),
        ("allowed_schemes", ["file"]),
        ("allowed_schemes", ["https", "https"]),
        ("unexpected", True),
    ],
)
def test_network_limits_are_enforced(key: str, value: object) -> None:
    data = fixture()
    data["remote_source"]["network_controls"][key] = value
    assert list(VALIDATOR.iter_errors(data))


def test_domain_network_limits() -> None:
    controls = controls_from(fixture())
    changes: dict[str, Any]
    assert controls.allowed_schemes <= SCHEMES
    for changes in (
        {"maximum_redirects": 6},
        {"timeout_seconds": 0},
        {"timeout_seconds": True},
        {"maximum_response_bytes": 0},
        {"allowed_schemes": frozenset()},
        {"allowed_schemes": frozenset({"ftp"})},
    ):
        with pytest.raises(ValueError):
            replace(controls, **changes)


@pytest.mark.parametrize("url", ["ftp://a.example", "file:///etc/passwd", "gopher://a", "x", ""])
def test_url_must_be_http_or_https(url: str) -> None:
    data = fixture()
    data["remote_source"]["url"] = url
    assert list(VALIDATOR.iter_errors(data))
    with pytest.raises(ValueError):
        SourceDescriptor(url=url, source_type="XYZ")


def test_source_types_match_shared_schema() -> None:
    assert set(SCHEMA["properties"]["source_type"]["enum"]) == SOURCE_TYPES
    with pytest.raises(ValueError):
        SourceDescriptor(url="https://a.example/x", source_type="SFTP")


def test_frozen_domain_invariants() -> None:
    source = source_from(fixture())
    source.require_scope("tenant_acme_001")
    with pytest.raises(FrozenInstanceError):
        source.tenant_id = "x"  # type: ignore[misc]
    with pytest.raises(ValueError, match="scope"):
        source.require_scope("tenant_other")
    changes: dict[str, Any]
    for changes in (
        {"artifact_id": UUID(int=1)},
        {"tenant_id": " "},
        {"provider_policy_id": ""},
        {"project_id": " "},
        {"network_controls": replace(source.network_controls, allowed_schemes=frozenset({"http"}))},
    ):
        with pytest.raises(ValueError):
            replace(source, **changes)


@pytest.mark.parametrize(
    "field", ["schema_version", "remote_source", "artifact", "lineage", "outbox"]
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
        ("outbox", "event_type", "RemoteSourceDeleted"),
        ("outbox", "url", "https://leak.example.invalid"),
        ("lineage", "source_request_id", ""),
        ("license_attestation", "attested_at", "not-a-date"),
        ("data_source", "data_source_id", "nope"),
        ("remote_source", "extra", 1),
    ],
)
def test_invalid_binding_values(section: str, key: str, value: object) -> None:
    data = fixture()
    data[section][key] = value
    assert list(VALIDATOR.iter_errors(data))


def test_top_level_is_closed_and_versioned() -> None:
    data = fixture()
    data["extra"] = 1
    assert list(VALIDATOR.iter_errors(data))
    data = fixture()
    data["schema_version"] = "2.0.0"
    assert list(VALIDATOR.iter_errors(data))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["outbox"].update(remote_source_id="rs_other_000001"),
        lambda d: d["outbox"].update(policy_snapshot_id="pps_other_00001"),
        lambda d: d["license_attestation"].update(policy_snapshot_id="pps_other_00001"),
        lambda d: d["data_source"].update(remote_source_id="rs_other_000001"),
        lambda d: d["data_source"].update(provider_id="other-provider"),
        lambda d: d.update(tenant_id="tenant_other_01"),
    ],
)
def test_binding_equality_is_enforced(mutate: Any) -> None:
    data = copy.deepcopy(fixture())
    mutate(data)
    with pytest.raises(ValueError, match="differs"):
        validate_persistence_record(data)


def test_tenant_is_optional_and_nullable() -> None:
    data = fixture()
    data["tenant_id"] = None
    VALIDATOR.validate(data)
    del data["tenant_id"]
    VALIDATOR.validate(data)
    data["tenant_id"] = ""
    assert list(VALIDATOR.iter_errors(data))
