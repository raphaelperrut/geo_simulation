"""FOUND-0045: per-job DiagnosticBundle, central redaction and tenant isolation."""

import copy
import dataclasses
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.diagnostic_bundle import (
    ArtifactRef,
    DiagnosticBundle,
    LogEntry,
    MetricSample,
    build_diagnostic_bundle,
    new_bundle_id,
    redact_text,
    sanitize_environment,
)
from contexts.processing.domain.job import Job

pytestmark = pytest.mark.contract_api

ROOT = Path(__file__).resolve().parents[3]
PUBLIC = ROOT / "contexts/processing/contracts-public"
CONTRACT = "found_0045_definir_pacote_de_diagnostico_por_job_persistence.json"
NOW = datetime(2026, 11, 20, tzinfo=UTC)
CORPUS = [
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZW5hbnQtYiJ9.c2lnbmF0dXJlLXNpZw",
    "Bearer abcDEF123456.token-value",
    "AKIAIOSFODNN7EXAMPLE",
    "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
]


def uid(n: int) -> UUID:
    return UUID(f"00000000-0000-7000-8000-{n:012d}")


def job(tenant: int = 2, job_id: int = 10) -> Job:
    return Job(
        job_id=uid(job_id),
        operation_id=uid(6),
        tenant_id=uid(tenant),
        organization_id=uid(3),
        project_id=uid(4),
        state="FAILED",
        idempotency_key="idem-1",
        operation_fingerprint="fingerprint-0000001",
        input_hash="a" * 64,
        created_at=NOW,
        updated_at=NOW,
    )


def scope(j: Job, **fields: Any) -> dict[str, Any]:
    return {"tenant_id": j.tenant_id, "job_id": j.job_id, **fields}


def build(j: Job, **changes: Any) -> DiagnosticBundle:
    values: dict[str, Any] = {
        "lineage": "vmpipe:6a7bcf4a2ccb",
        "generated_at": NOW,
        "logs": [scope(j, timestamp=NOW, level="ERROR", message="boom")],
        "metrics": [scope(j, name="job.duration", value=1.5, unit="s")],
        "artifacts": [
            scope(
                j,
                artifact_id="art-12345678",
                kind="log_excerpt",
                sha256="b" * 64,
                size_bytes=3,
                redacted=True,
            )
        ],
        "environment": {"python_version": "3.12.10"},
        "error_code": "TIMEOUT_EXCEEDED",
    }
    values.update(changes)
    return build_diagnostic_bundle(j, **values)


def validator() -> Draft202012Validator:
    schema = json.loads((PUBLIC / CONTRACT).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def example(kind: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / f"examples/{kind}/found-0045.json").read_text())
    return data


def test_examples_projection_and_contract_shape() -> None:
    v = validator()
    assert not list(v.iter_errors(example("valid")))
    assert len(list(v.iter_errors(example("invalid")))) >= 6
    assert (PUBLIC / CONTRACT).read_bytes() == (ROOT / "05-contracts" / CONTRACT).read_bytes()
    schema = json.loads((PUBLIC / CONTRACT).read_text())
    assert schema["additionalProperties"] is False
    assert schema["properties"]["schema_version"] == {"const": "1.0.0"}
    assert schema["$defs"]["artifact_ref"]["properties"]["redacted"] == {"const": True}


@pytest.mark.parametrize(
    "fn",
    [
        lambda d: d.update(schema_version="2.0.0"),
        lambda d: d.update(tenant_id="tenant-b"),
        lambda d: d.update(correlation_id="short"),
        lambda d: d.update(extra=1),
        lambda d: d.pop("job_id"),
        lambda d: d["environment"].update(AWS_SECRET_ACCESS_KEY="x"),
        lambda d: d["artifacts"][0].update(redacted=False),
        lambda d: d["artifacts"][0].update(path="/srv/x"),
        lambda d: d["logs"][0].update(level="TRACE"),
    ],
)
def test_contract_rejects(fn: Any) -> None:
    data = copy.deepcopy(example("valid"))
    fn(data)
    assert list(validator().iter_errors(data))


def test_built_bundle_matches_contract() -> None:
    out = build(job()).to_dict()
    assert not list(validator().iter_errors(out))
    assert out["tenant_id"] == str(uid(2)) and out["version"] == 1


@pytest.mark.parametrize("secret", CORPUS)
def test_secrets_never_leave(secret: str) -> None:
    j = job()
    message = (
        f"call failed Authorization: Bearer {secret}; Cookie: sid=abc token={secret} "
        f"password=hunter2 at /srv/app/x.py C:\\Users\\zqxuser\\k.pem ~/.ssh/id_rsa\n"
        'Traceback (most recent call last):\n  File "/srv/app/x.py", line 3, in f\n'
    )
    bundle = build(
        j,
        logs=[scope(j, timestamp=NOW, level="ERROR", message=message + "\x1b[31mINJECT")],
        environment={"python_version": f"3.12 token={secret}", "AWS_SECRET": secret, "HOME": "/r"},
    )
    out = json.dumps(bundle.to_dict())
    for leak in (secret, "hunter2", "/srv", "Traceback", "sid=abc", "zqxuser", "id_rsa", "\\u001b"):
        assert leak not in out
    assert "[REDACTED]" in out
    assert set(bundle.environment) == {"python_version"}
    assert not list(validator().iter_errors(bundle.to_dict()))


def test_redact_text_is_idempotent_and_bounded() -> None:
    raw = "Authorization: Bearer abc.def password=x /etc/passwd " + "z" * 5000
    once = redact_text(raw)
    assert redact_text(once) == once and len(once) <= 1000
    assert redact_text("plain message 42") == "plain message 42"


def test_cross_tenant_records_are_rejected() -> None:
    a, b = job(tenant=2), job(tenant=9, job_id=19)
    for key, rec in (
        ("logs", scope(b, timestamp=NOW, level="INFO", message="from tenant b")),
        ("metrics", scope(b, name="x", value=1, unit="s")),
        (
            "artifacts",
            scope(
                b,
                artifact_id="art-12345678",
                kind="k",
                sha256="c" * 64,
                size_bytes=1,
                redacted=True,
            ),
        ),
    ):
        with pytest.raises(ValueError, match="scope"):
            build(a, **{key: [rec]})
    with pytest.raises(ValueError, match="scope"):  # same tenant, other job
        build(
            a,
            logs=[
                {
                    "tenant_id": a.tenant_id,
                    "job_id": uid(99),
                    "timestamp": NOW,
                    "level": "INFO",
                    "message": "x",
                }
            ],
        )
    with pytest.raises(ValueError, match="scope"):  # unscoped record fails closed
        build(a, logs=[{"timestamp": NOW, "level": "INFO", "message": "x"}])
    bundle_a, bundle_b = build(a), build(b)
    assert str(uid(9)) not in json.dumps(bundle_a.to_dict())
    assert str(uid(2)) not in json.dumps(bundle_b.to_dict())
    assert bundle_a.correlation_id != bundle_b.correlation_id
    assert bundle_a.bundle_id != bundle_b.bundle_id


def test_ids_are_opaque_and_server_generated() -> None:
    ids = {new_bundle_id() for _ in range(50)}
    assert len(ids) == 50 and all(i.startswith("diag-") for i in ids)
    j = job()
    bundle = build(j)
    for opaque in (bundle.bundle_id, bundle.correlation_id):
        assert str(j.tenant_id) not in opaque and str(j.job_id) not in opaque
    assert bundle.lineage == "vmpipe:6a7bcf4a2ccb"


def test_domain_invariants_and_immutability() -> None:
    bundle = build(job())
    with pytest.raises(dataclasses.FrozenInstanceError):
        bundle.version = 2  # type: ignore[misc]
    with pytest.raises(TypeError):
        bundle.environment["runtime"] = "x"  # type: ignore[index]
    base = {f.name: getattr(bundle, f.name) for f in dataclasses.fields(bundle)}
    cases: list[tuple[dict[str, Any], str]] = [
        ({"schema_version": "2.0.0"}, "schema_version"),
        ({"bundle_id": "bad id"}, "opaque"),
        ({"correlation_id": "x"}, "opaque"),
        ({"tenant_id": UUID(int=1)}, "UUIDv7"),
        ({"generated_at": datetime(2026, 1, 1)}, "timezone"),
        ({"lineage": ""}, "lineage"),
        ({"version": 0}, "version"),
        ({"error_code": "NOT_IN_CATALOG"}, "catalog"),
        ({"environment": {"HOME": "/root"}}, "environment"),
        ({"artifacts": bundle.artifacts * 2}, "duplicate"),
        ({"logs": bundle.logs * 1001}, "limits"),
    ]
    for change, match in cases:
        with pytest.raises(ValueError, match=match):
            DiagnosticBundle(**{**base, **change})


def test_entry_invariants() -> None:
    with pytest.raises(ValueError, match="redacted"):
        LogEntry(NOW, "INFO", "token=abc")
    with pytest.raises(ValueError, match="level"):
        LogEntry(NOW, "TRACE", "x")
    for bad in (float("nan"), float("inf"), True, "1"):
        with pytest.raises(ValueError, match="metric value"):
            MetricSample("job.duration", bad, "s")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="name"):
        MetricSample("Bad Name", 1, "s")
    for change in (
        {"artifact_id": "/srv/x"},
        {"sha256": "zz"},
        {"size_bytes": -1},
        {"redacted": False},
        {"kind": "Bad"},
    ):
        values = {
            "artifact_id": "art-12345678",
            "kind": "k",
            "sha256": "d" * 64,
            "size_bytes": 1,
            **change,
        }
        with pytest.raises(ValueError):
            ArtifactRef(**values)  # type: ignore[arg-type]
    assert sanitize_environment(None) == {}
