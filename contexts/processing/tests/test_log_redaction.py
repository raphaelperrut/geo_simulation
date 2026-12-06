"""FOUND-0046: structured log conventions, redaction, tenant scope and level policy."""

import dataclasses
import json
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import pytest

from contexts.processing.domain.event_envelope import EventEnvelope
from contexts.processing.domain.logging import (
    ALLOWED_FIELDS,
    REDACTED,
    Environment,
    LogEntry,
    LogLevel,
    LogPolicy,
    LogScope,
    exception_fields,
    new_entry,
    promote,
    redact,
    redact_headers,
)

pytestmark = pytest.mark.contract_api

NOW = datetime(2026, 11, 20, tzinfo=UTC)
TENANT_A = "00000000-0000-7000-8000-00000000000a"
TENANT_B = "00000000-0000-7000-8000-00000000000b"
PEM = "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASC\n-----END PRIVATE KEY-----"
CORPUS = [
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZW5hbnQtYiJ9.c2lnbmF0dXJlLXNpZw",
    "Bearer abcDEF123456.token-value",
    "password=hunter2-super",
    "login failed password: hunter2-super",
    PEM,
    "GET /cb?code=abc123&state=x",
    "GET /x?access_token=abc123secret&page=2",
    "https://h/api?api_key=KEY123&x=1",
    "Authorization: Basic dXNlcjpwYXNz",
    "Cookie: session=abc123",
]
LEAKS = ["hunter2", "dXNlcjpwYXNz", "abc123", "KEY123", "MIIEvQ", "eyJhbGci", "PRIVATE KEY"]


def envelope(tenant: str = TENANT_A, correlation: str | None = None) -> EventEnvelope:
    return EventEnvelope(
        event_id="evt-00000001",
        event_category="DomainEvent",
        event_type="workflow_run.created",
        event_version="1.0.0",
        tenant_id=tenant,
        organization_id="org-00000001",
        project_id="prj-00000001",
        aggregate_id="agg-00000001",
        aggregate_version=1,
        occurred_at=NOW,
        correlation_id=correlation or str(uuid4()),
        causation_id=None,
        actor_id="actor-0001",
        payload={},
    )


def entry(**kw: Any) -> LogEntry:
    base: dict[str, Any] = dict(
        timestamp=NOW,
        level=LogLevel.INFO,
        message="job started",
        correlation_id=str(uuid4()),
        tenant_id=TENANT_A,
    )
    return LogEntry(**{**base, **kw})


@pytest.mark.parametrize("secret", CORPUS)
def test_secrets_never_reach_the_serialized_record(secret: str) -> None:
    built = new_entry(envelope(), LogLevel.ERROR, f"failed: {secret} end", NOW)
    serialized = built.to_json()
    assert not [leak for leak in LEAKS if leak in serialized]
    assert redact(redact(secret)) == redact(secret)


def test_unredacted_message_is_rejected_by_the_entry() -> None:
    with pytest.raises(ValueError, match="redacted"):
        entry(message="Bearer abcDEF123456.token-value")


def test_header_blocklist_and_other_values() -> None:
    headers = {
        "Authorization": "Bearer x",
        "cookie": "a=b",
        "Set-Cookie": "a=b",
        "X-Api-Key": "k",
        "Proxy-Authorization": "p",
        "Accept": "text/plain",
        "X-Trace": "password=abc",
    }
    out = redact_headers(headers)
    for name in ("Authorization", "cookie", "Set-Cookie", "X-Api-Key", "Proxy-Authorization"):
        assert out[name] == REDACTED
    assert out["Accept"] == "text/plain"
    assert "abc" not in out["X-Trace"]


def test_closed_schema_rejects_unknown_and_payload_fields() -> None:
    assert {"component", "error_type", "error_code"} == ALLOWED_FIELDS
    for bad in ({"payload": "x"}, {"body": "x"}, {"tenant_id": TENANT_B}, {"Authorization": "x"}):
        with pytest.raises(ValueError, match="closed log schema"):
            entry(level=LogLevel.ERROR, fields=bad)
    with pytest.raises(ValueError, match="invalid value"):
        entry(fields={"component": "has space and secret=1"})


def test_info_and_debug_carry_no_error_data() -> None:
    for level in (LogLevel.DEBUG, LogLevel.INFO):
        with pytest.raises(ValueError, match="no error data"):
            entry(level=level, fields={"error_code": "VALIDATION_FAILED"})
    assert entry(level=LogLevel.INFO, fields={"component": "worker"}).fields == {
        "component": "worker"
    }


def test_exception_is_logged_as_type_and_code_only() -> None:
    # Sentinel with non-hex letters: random hex ids in the record can never contain it.
    exc = RuntimeError("secret=zqxsentinel Traceback (most recent call last) /srv/app/x.py")
    built = new_entry(
        envelope(), LogLevel.ERROR, "step failed", NOW, exception_fields(exc, "INTERNAL_ERROR")
    )
    record = built.to_record()
    assert record["error_type"] == "RuntimeError"
    assert record["error_code"] == "INTERNAL_ERROR"
    assert "zqxsentinel" not in built.to_json() and "/srv" not in built.to_json()


def test_tenant_is_mandatory_and_never_mixed() -> None:
    with pytest.raises(ValueError, match="tenant_id"):
        entry(tenant_id="")
    with pytest.raises(TypeError):
        LogEntry(NOW, LogLevel.INFO, "m", str(uuid4()))  # type: ignore[call-arg]
    built = new_entry(envelope(TENANT_A), LogLevel.INFO, "ok", NOW)
    assert built.tenant_id == TENANT_A
    assert TENANT_B not in built.to_json()
    other = new_entry(envelope(TENANT_B), LogLevel.INFO, "ok", NOW)
    assert TENANT_A not in other.to_json()


def test_entry_inherits_envelope_correlation_and_scope() -> None:
    env = envelope(correlation="corr-00000001")
    built = new_entry(env, LogLevel.INFO, "ok", NOW)
    assert (built.correlation_id, built.scope) == (
        env.correlation_id,
        LogScope("org-00000001", "prj-00000001"),
    )


@pytest.mark.parametrize(
    "correlation",
    [f"corr-{TENANT_A}", TENANT_A, "short", "has space in it", "host/route/path"],
)
def test_correlation_id_must_be_opaque(correlation: str) -> None:
    with pytest.raises(ValueError, match="correlation_id"):
        entry(correlation_id=correlation)


def test_scope_and_entry_invariants_and_immutability() -> None:
    with pytest.raises(ValueError, match="organization_id"):
        LogScope(project_id="prj-00000001")
    with pytest.raises(ValueError, match="timestamp"):
        entry(timestamp=datetime(2026, 1, 1))
    with pytest.raises(ValueError, match="level"):
        entry(level="INFO")
    with pytest.raises(ValueError, match="redacted"):
        entry(message="")
    built = entry()
    with pytest.raises(dataclasses.FrozenInstanceError):
        built.message = "x"  # type: ignore[misc]
    with pytest.raises(TypeError):
        built.fields["component"] = "x"  # type: ignore[index]
    assert json.loads(built.to_json())["level"] == "INFO"


def test_prod_rejects_debug_and_promotion_never_carries_it() -> None:
    with pytest.raises(ValueError, match="not allowed in PROD"):
        LogPolicy(Environment.PROD, LogLevel.DEBUG)
    dev = LogPolicy(Environment.DEV, LogLevel.DEBUG)
    with pytest.raises(ValueError, match="promoted to PROD"):
        promote(dev, Environment.PROD)
    staging = promote(dev, Environment.STAGING)
    assert staging.environment is Environment.STAGING
    prod = promote(LogPolicy(Environment.STAGING, LogLevel.INFO), Environment.PROD)
    assert prod.admits(entry(level=LogLevel.WARNING))
    assert not prod.admits(entry(level=LogLevel.DEBUG))
