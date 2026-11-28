"""FOUND-0045: per-job DiagnosticBundle (logs, metrics, environment, redacted artifacts).

Governed by ADR-034/035.

Pure domain. A bundle belongs to exactly one tenant and one Job. Every free-text value goes through
one central redaction (``redact_text``): secrets, tokens, auth/cookie headers, local paths and stack
traces never reach the bundle. Source records that carry another tenant's id are rejected, never
filtered silently. Artifacts are opaque references (id + sha256), never paths or URIs.
"""

import math
import re
import secrets
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any
from uuid import UUID

from contexts.processing.domain.error_taxonomy import _SECRET_VALUE, ERROR_CATALOG, REDACTED
from contexts.processing.domain.job import Job
from contexts.processing.domain.workflow_run import _require_aware, _require_uuid7

BUNDLE_SCHEMA_VERSION = "1.0.0"
MAX_TEXT_LENGTH = 1000
MAX_LOGS = 1000
MAX_METRICS = 500
MAX_ARTIFACTS = 200
LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
ENVIRONMENT_ALLOWLIST = frozenset({"python_version", "runtime", "service_version", "region"})
OPAQUE_ID = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
LINEAGE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9:._/-]{2,199}$")
METRIC_NAME = re.compile(r"^[a-z][a-z0-9_.]{0,127}$")
UNIT = re.compile(r"^[A-Za-z0-9_/%.-]{1,32}$")
KIND = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")

REDACTED_PATH = "[REDACTED_PATH]"
REDACTED_TRACE = "[REDACTED_TRACE]"
_HEADER = re.compile(
    r"\b(authorization|proxy-authorization|cookie|set-cookie|x-api-key)\s*[:=]\s*[^\r\n]*",
    re.IGNORECASE,
)
_KEY_VALUE = re.compile(
    r"\b(password|passwd|secret|token|api[_-]?key|credential)s?\s*[:=]\s*\S+", re.IGNORECASE
)
_TRACE = re.compile(r"Traceback \(most recent call last\).*|File \"[^\"]*\", line \d+.*", re.DOTALL)
_PATH = re.compile(
    r"(?:(?<![\w.:/])(?:~|\.{1,2})?(?:/[^\s/:\"'<>|]+){2,}|\b[A-Za-z]:\\[^\s\"'<>|]+|~/[^\s]+)"
)
_SPACES = re.compile(r"\s+")


def redact_text(value: str) -> str:
    """Single redaction point: control chars, headers, secrets, traces and local paths."""
    cleaned = "".join(
        " " if ch.isspace() else ch
        for ch in value
        if ch.isspace() or ord(ch) >= 0x20 and ch != "\x7f" and not 0x80 <= ord(ch) <= 0x9F
    )
    cleaned = _TRACE.sub(REDACTED_TRACE, cleaned)
    cleaned = _HEADER.sub(lambda m: f"{m.group(1)}: {REDACTED}", cleaned)
    cleaned = _KEY_VALUE.sub(lambda m: f"{m.group(1)}={REDACTED}", cleaned)
    cleaned = _SECRET_VALUE.sub(REDACTED, cleaned)
    cleaned = _PATH.sub(REDACTED_PATH, cleaned)
    return _SPACES.sub(" ", cleaned).strip()[:MAX_TEXT_LENGTH]


def _require_redacted(value: str, name: str) -> None:
    if not isinstance(value, str) or not value or redact_text(value) != value:
        raise ValueError(f"{name} must be non-empty and already redacted")


def new_bundle_id() -> str:
    """Server-generated, opaque id: random only, never derived from tenant, job or host."""
    return "diag-" + secrets.token_urlsafe(18)


@dataclass(frozen=True)
class LogEntry:
    timestamp: datetime
    level: str
    message: str

    def __post_init__(self) -> None:
        _require_aware(self.timestamp, "log timestamp")
        if self.level not in LOG_LEVELS:
            raise ValueError("invalid log level")
        _require_redacted(self.message, "log message")


@dataclass(frozen=True)
class MetricSample:
    name: str
    value: float
    unit: str

    def __post_init__(self) -> None:
        if not METRIC_NAME.match(self.name):
            raise ValueError("invalid metric name")
        if isinstance(self.value, bool) or not isinstance(self.value, int | float):
            raise ValueError("metric value must be a number")
        if not math.isfinite(self.value):
            raise ValueError("metric value must be finite")
        if not UNIT.match(self.unit):
            raise ValueError("invalid metric unit")


@dataclass(frozen=True)
class ArtifactRef:
    """Opaque reference to a redacted artifact; never a path or URI."""

    artifact_id: str
    kind: str
    sha256: str
    size_bytes: int
    redacted: bool = True

    def __post_init__(self) -> None:
        if not OPAQUE_ID.match(self.artifact_id):
            raise ValueError("artifact_id must be an opaque id")
        if not KIND.match(self.kind):
            raise ValueError("invalid artifact kind")
        if not SHA256.match(self.sha256):
            raise ValueError("sha256 must be a lowercase hex digest")
        if isinstance(self.size_bytes, bool) or self.size_bytes < 0:
            raise ValueError("size_bytes must not be negative")
        if self.redacted is not True:
            raise ValueError("only redacted artifacts may enter a bundle")


def sanitize_environment(raw: Mapping[str, Any] | None) -> dict[str, str]:
    """Strict allowlist of keys; string values are redacted."""
    return {
        key: redact_text(value)
        for key, value in (raw or {}).items()
        if key in ENVIRONMENT_ALLOWLIST and isinstance(value, str) and redact_text(value)
    }


@dataclass(frozen=True)
class DiagnosticBundle:
    """Immutable per-job bundle; one tenant, one Job. Build through ``build_diagnostic_bundle``."""

    bundle_id: str
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None
    job_id: UUID
    job_state: str
    correlation_id: str
    lineage: str
    generated_at: datetime
    error_code: str | None = None
    logs: tuple[LogEntry, ...] = ()
    metrics: tuple[MetricSample, ...] = ()
    environment: Mapping[str, str] = field(default_factory=dict)
    artifacts: tuple[ArtifactRef, ...] = ()
    version: int = 1
    schema_version: str = BUNDLE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != BUNDLE_SCHEMA_VERSION:
            raise ValueError("unsupported bundle schema_version")
        if not OPAQUE_ID.match(self.bundle_id) or not OPAQUE_ID.match(self.correlation_id):
            raise ValueError("bundle_id and correlation_id must be opaque ids")
        for value, name in (
            (self.tenant_id, "tenant_id"),
            (self.organization_id, "organization_id"),
            (self.job_id, "job_id"),
        ):
            _require_uuid7(value, name)
        if self.project_id is not None:
            _require_uuid7(self.project_id, "project_id")
        _require_aware(self.generated_at, "generated_at")
        if not LINEAGE.match(self.lineage):
            raise ValueError("lineage must identify the producing run")
        if self.version < 1:
            raise ValueError("version must be positive")
        if self.error_code is not None and self.error_code not in ERROR_CATALOG:
            raise ValueError("error_code must be a FOUND-0044 catalog code")
        if (
            len(self.logs) > MAX_LOGS
            or len(self.metrics) > MAX_METRICS
            or len(self.artifacts) > MAX_ARTIFACTS
        ):
            raise ValueError("bundle exceeds size limits")
        if len({a.artifact_id for a in self.artifacts}) != len(self.artifacts):
            raise ValueError("duplicate artifact_id")
        if sanitize_environment(self.environment) != dict(self.environment):
            raise ValueError("environment must satisfy the allowlist and be redacted")
        object.__setattr__(self, "environment", MappingProxyType(dict(self.environment)))

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "bundle_id": self.bundle_id,
            "tenant_id": str(self.tenant_id),
            "organization_id": str(self.organization_id),
            "project_id": None if self.project_id is None else str(self.project_id),
            "job_id": str(self.job_id),
            "job_state": self.job_state,
            "error_code": self.error_code,
            "correlation_id": self.correlation_id,
            "lineage": self.lineage,
            "version": self.version,
            "generated_at": self.generated_at.isoformat(),
            "logs": [
                {"timestamp": e.timestamp.isoformat(), "level": e.level, "message": e.message}
                for e in self.logs
            ],
            "metrics": [{"name": m.name, "value": m.value, "unit": m.unit} for m in self.metrics],
            "environment": dict(self.environment),
            "artifacts": [
                {
                    "artifact_id": a.artifact_id,
                    "kind": a.kind,
                    "sha256": a.sha256,
                    "size_bytes": a.size_bytes,
                    "redacted": a.redacted,
                }
                for a in self.artifacts
            ],
        }


def _own(records: Iterable[Mapping[str, Any]], job: Job, what: str) -> list[Mapping[str, Any]]:
    """Fail closed: every source record must be explicitly scoped to this tenant and Job."""
    owned = list(records)
    for record in owned:
        if record.get("tenant_id") != job.tenant_id or record.get("job_id") != job.job_id:
            raise ValueError(f"{what} record outside the tenant/job scope of the bundle")
    return owned


def build_diagnostic_bundle(
    job: Job,
    *,
    lineage: str,
    generated_at: datetime,
    logs: Iterable[Mapping[str, Any]] = (),
    metrics: Iterable[Mapping[str, Any]] = (),
    artifacts: Iterable[Mapping[str, Any]] = (),
    environment: Mapping[str, Any] | None = None,
    error_code: str | None = None,
    correlation_id: str | None = None,
    bundle_id: str | None = None,
    version: int = 1,
) -> DiagnosticBundle:
    """Bundle for ``job``: raw text is redacted here; foreign-tenant/job records raise."""
    return DiagnosticBundle(
        bundle_id=bundle_id or new_bundle_id(),
        tenant_id=job.tenant_id,
        organization_id=job.organization_id,
        project_id=job.project_id,
        job_id=job.job_id,
        job_state=job.state,
        correlation_id=correlation_id or "corr-" + secrets.token_urlsafe(18),
        lineage=lineage,
        generated_at=generated_at,
        error_code=error_code,
        logs=tuple(
            LogEntry(r["timestamp"], r["level"], redact_text(str(r["message"])) or REDACTED)
            for r in _own(logs, job, "log")
        ),
        metrics=tuple(
            MetricSample(r["name"], r["value"], r["unit"]) for r in _own(metrics, job, "metric")
        ),
        environment=sanitize_environment(environment),
        artifacts=tuple(
            ArtifactRef(
                r["artifact_id"], r["kind"], r["sha256"], r["size_bytes"], r.get("redacted", False)
            )
            for r in _own(artifacts, job, "artifact")
        ),
        version=version,
    )
