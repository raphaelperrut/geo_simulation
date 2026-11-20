"""FOUND-0046: structured log conventions (fields, scope, redaction, levels; ADR-034).

Pure domain, owned by Processing; AI and Storage consume it (they do not write here). A log
entry has a closed schema (deny-by-default): a key outside ``ALLOWED_FIELDS`` is rejected, never
logged and filtered later. ``redact`` is the single redaction point for free text and extends
the central ``redact_text`` of FOUND-0045 with PEM private keys and sensitive query parameters;
redaction runs before the entry exists, hence before any serialization or persistence.
``tenant_id`` and ``correlation_id`` are the ones of the FOUND-0026 envelope; an entry without
explicit tenant is invalid. Exceptions are logged as type + code + correlation_id, never
``str(exc)`` or a traceback.
"""

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum, StrEnum
from types import MappingProxyType
from typing import Any

from contexts.processing.domain.diagnostic_bundle import OPAQUE_ID, redact_text
from contexts.processing.domain.event_envelope import EventEnvelope
from contexts.processing.domain.workflow_run import _require_aware

LOG_SCHEMA_VERSION = "1.0.0"
REDACTED = "[REDACTED]"
MAX_MESSAGE_LENGTH = 1000
# Closed set of extra fields; anything else is rejected. No payload, body or free-form context.
ALLOWED_FIELDS = frozenset({"component", "error_type", "error_code"})
ERROR_FIELDS = frozenset({"error_type", "error_code"})
FIELD_VALUE = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
HEADER_BLOCKLIST = frozenset(
    {"authorization", "cookie", "set-cookie", "x-api-key", "proxy-authorization"}
)
_PEM = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.DOTALL
)
_SENSITIVE_QUERY = re.compile(
    r"([?&;](?:[A-Za-z0-9_.-]*(?:token|secret|password|passwd|api[_-]?key|key|signature|sig|"
    r"credential|session|code|auth)[A-Za-z0-9_.-]*)=)[^&\s#\"']*",
    re.IGNORECASE,
)


class LogLevel(IntEnum):
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50


class Environment(StrEnum):
    DEV = "DEV"
    STAGING = "STAGING"
    PROD = "PROD"


# Minimum level admitted per environment (conventions only; runtime wiring is out of scope).
MIN_LEVEL_FLOOR: Mapping[Environment, LogLevel] = MappingProxyType(
    {
        Environment.DEV: LogLevel.DEBUG,
        Environment.STAGING: LogLevel.DEBUG,
        Environment.PROD: LogLevel.INFO,
    }
)


def redact(value: str) -> str:
    """The only redaction function for log text (Processing, AI and Storage must call this one)."""
    if not isinstance(value, str):
        raise ValueError("only text can be redacted")
    cleaned = _PEM.sub(REDACTED, value)
    cleaned = _SENSITIVE_QUERY.sub(lambda m: m.group(1) + REDACTED, cleaned)
    return redact_text(cleaned)[:MAX_MESSAGE_LENGTH]


def redact_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Blocklisted headers become ``[REDACTED]``; every other value goes through ``redact``."""
    return {
        name: REDACTED if name.lower() in HEADER_BLOCKLIST else redact(str(value))
        for name, value in headers.items()
    }


def _require_opaque(value: str, name: str) -> None:
    if not isinstance(value, str) or not OPAQUE_ID.match(value):
        raise ValueError(f"{name} must be an opaque id")


@dataclass(frozen=True)
class LogScope:
    """Tenant scope; organization/project are optional opaque ids, as in the event envelope."""

    organization_id: str | None = None
    project_id: str | None = None

    def __post_init__(self) -> None:
        for name in ("organization_id", "project_id"):
            value = getattr(self, name)
            if value is not None:
                _require_opaque(value, name)
        if self.project_id is not None and self.organization_id is None:
            raise ValueError("project scope requires organization_id")


def validate_fields(level: LogLevel, fields: Mapping[str, str]) -> Mapping[str, str]:
    """Deny-by-default: unknown keys are rejected; error fields only from WARNING upward."""
    unknown = set(fields) - ALLOWED_FIELDS
    if unknown:
        raise ValueError("field outside the closed log schema: " + ", ".join(sorted(unknown)))
    if level < LogLevel.WARNING and set(fields) & ERROR_FIELDS:
        raise ValueError("DEBUG/INFO entries carry no error data")
    for key, value in fields.items():
        if not isinstance(value, str) or not FIELD_VALUE.match(value):
            raise ValueError(f"invalid value for field {key}")
    return MappingProxyType(dict(fields))


@dataclass(frozen=True)
class LogEntry:
    timestamp: datetime
    level: LogLevel
    message: str
    correlation_id: str
    tenant_id: str
    scope: LogScope = field(default_factory=LogScope)
    fields: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_aware(self.timestamp, "log timestamp")
        if not isinstance(self.level, LogLevel):
            raise ValueError("invalid log level")
        if (
            not isinstance(self.message, str)
            or not self.message
            or redact(self.message) != self.message
        ):
            raise ValueError("message must be non-empty and already redacted")
        _require_opaque(self.tenant_id, "tenant_id")
        _require_opaque(self.correlation_id, "correlation_id")
        if self.tenant_id in self.correlation_id or self.correlation_id in self.tenant_id:
            raise ValueError("correlation_id must not be derived from tenant_id")
        object.__setattr__(self, "fields", validate_fields(self.level, self.fields))

    def to_record(self) -> dict[str, Any]:
        """Closed serializable record; only built from already redacted values."""
        record: dict[str, Any] = {
            "schema_version": LOG_SCHEMA_VERSION,
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.name,
            "message": self.message,
            "correlation_id": self.correlation_id,
            "tenant_id": self.tenant_id,
            "scope": {
                "organization_id": self.scope.organization_id,
                "project_id": self.scope.project_id,
            },
        }
        record.update(self.fields)
        return record

    def to_json(self) -> str:
        return json.dumps(self.to_record(), sort_keys=True, ensure_ascii=True)


def new_entry(
    envelope: EventEnvelope,
    level: LogLevel,
    message: str,
    timestamp: datetime,
    fields: Mapping[str, str] | None = None,
) -> LogEntry:
    """Entry correlated with an envelope: tenant, correlation and scope are inherited."""
    return LogEntry(
        timestamp=timestamp,
        level=level,
        message=redact(message),
        correlation_id=envelope.correlation_id,
        tenant_id=envelope.tenant_id,
        scope=LogScope(envelope.organization_id, envelope.project_id),
        fields=fields or {},
    )


def exception_fields(exc: BaseException, error_code: str) -> dict[str, str]:
    """Exception as type + code only: never ``str(exc)`` nor ``exc_info`` (no stack trace)."""
    return {"error_type": type(exc).__name__, "error_code": error_code}


@dataclass(frozen=True)
class LogPolicy:
    environment: Environment
    min_level: LogLevel

    def __post_init__(self) -> None:
        if not isinstance(self.environment, Environment) or not isinstance(
            self.min_level, LogLevel
        ):
            raise ValueError("invalid log policy")
        if self.min_level < MIN_LEVEL_FLOOR[self.environment]:
            raise ValueError(f"{self.min_level.name} is not allowed in {self.environment.value}")

    def admits(self, entry: LogEntry) -> bool:
        return entry.level >= self.min_level


def promote(policy: LogPolicy, target: Environment) -> LogPolicy:
    """Promotion never carries a DEBUG level into PROD: it is rejected, not downgraded silently."""
    if target is Environment.PROD and policy.min_level < LogLevel.INFO:
        raise ValueError("DEBUG policy cannot be promoted to PROD automatically")
    return LogPolicy(target, policy.min_level)
