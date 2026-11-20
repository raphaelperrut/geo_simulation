"""FOUND-0044: public error taxonomy (ERRORS.md v1.0.0, ADR-035) for Processing.

Pure domain. Stable error codes, retryability and safe messages. The public error never carries the
raw exception message, ``str(exc)``, stack trace, header, local path or secret: the message comes
from the catalog, ``details`` is a strict allowlist and every value is sanitized. Unmapped
exceptions fall back to ``INTERNAL_ERROR`` with a generic message (never pass-through).
"""

import re
import secrets
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any

ERROR_SCHEMA_VERSION = "1.0.0"
MAPPING_VERSION = "1.0.0"
CORRELATION_ID = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
ERROR_CODE = re.compile(r"^[A-Z][A-Z0-9_]{2,63}$")
MAX_DETAIL_VALUE_LENGTH = 200


# details: strict allowlist by key; values must be str/int/bool.
DETAILS_ALLOWLIST = frozenset({"field", "resource_type", "limit", "retry_after_seconds"})
# Key redaction runs first: these keys are dropped even if someone adds them to the allowlist.
_DENIED_KEY = re.compile(
    r"(authorization|cookie|token|api[_-]?key|password|passwd|secret|stack|trace|file|path|host|"
    r"internal[_-]?ip|credential|bearer)",
    re.IGNORECASE,
)
_SECRET_VALUE = re.compile(
    r"(eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]*"  # JWT
    r"|\bbearer\s+[A-Za-z0-9._~+/=-]+"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{12,}\b"  # AWS access key id
    r"|\b[A-Za-z0-9/+=]{40}\b)",  # AWS secret-like blob
    re.IGNORECASE,
)
REDACTED = "[REDACTED]"


def _sanitize_text(value: str) -> str:
    """Drop control/format characters and newlines (log injection), redact secrets, truncate."""
    cleaned = "".join(
        " " if ch.isspace() else ch
        for ch in value
        if ch.isspace() or unicodedata.category(ch) not in {"Cc", "Cf", "Cs", "Co", "Cn"}
    )
    cleaned = _SECRET_VALUE.sub(REDACTED, cleaned)
    return cleaned[:MAX_DETAIL_VALUE_LENGTH]


class ErrorCategory(StrEnum):
    """The 11 categories of ERRORS.md v1.0.0."""

    VALIDATION = "VALIDATION"
    AUTHENTICATION = "AUTHENTICATION"
    AUTHORIZATION = "AUTHORIZATION"
    POLICY = "POLICY"
    RESOURCE = "RESOURCE"
    GEOSPATIAL = "GEOSPATIAL"
    AI_BACKEND = "AI_BACKEND"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"
    CONFLICT = "CONFLICT"
    INTERNAL = "INTERNAL"


@dataclass(frozen=True)
class ErrorDefinition:
    """Catalog entry. ``error_code`` is stable and never reused with another meaning."""

    error_code: str
    category: ErrorCategory
    message: str
    retryable: bool

    def __post_init__(self) -> None:
        if not ERROR_CODE.match(self.error_code):
            raise ValueError("error_code must match ^[A-Z][A-Z0-9_]{2,63}$")
        if not isinstance(self.category, ErrorCategory):
            raise ValueError("category must be an ErrorCategory")
        if not self.message.strip() or _sanitize_text(self.message) != self.message:
            raise ValueError("catalog message must be non-blank, single-line and safe")
        if self.retryable and self.category in _NEVER_RETRYABLE:
            raise ValueError("CONFLICT/VALIDATION/POLICY are never retryable by default")


_NEVER_RETRYABLE = frozenset(
    {ErrorCategory.CONFLICT, ErrorCategory.VALIDATION, ErrorCategory.POLICY}
)

_DEFINITIONS = (
    ErrorDefinition(
        "VALIDATION_FAILED", ErrorCategory.VALIDATION, "The request is invalid.", False
    ),
    ErrorDefinition(
        "AUTHENTICATION_REQUIRED",
        ErrorCategory.AUTHENTICATION,
        "Authentication is required or invalid.",
        False,
    ),
    ErrorDefinition(
        "AUTHORIZATION_DENIED",
        ErrorCategory.AUTHORIZATION,
        "The caller is not allowed to perform this operation.",
        False,
    ),
    ErrorDefinition(
        "POLICY_VIOLATION",
        ErrorCategory.POLICY,
        "The operation violates an applicable policy.",
        False,
    ),
    ErrorDefinition(
        "RESOURCE_NOT_FOUND",
        ErrorCategory.RESOURCE,
        "The requested resource was not found.",
        False,
    ),
    ErrorDefinition(
        "GEOSPATIAL_INVALID",
        ErrorCategory.GEOSPATIAL,
        "The geospatial input is invalid.",
        False,
    ),
    ErrorDefinition(
        "AI_BACKEND_UNAVAILABLE",
        ErrorCategory.AI_BACKEND,
        "The AI backend is temporarily unavailable.",
        True,
    ),
    ErrorDefinition(
        "TIMEOUT_EXCEEDED", ErrorCategory.TIMEOUT, "The operation exceeded its time limit.", True
    ),
    ErrorDefinition(
        "CANCELLED_BY_REQUEST", ErrorCategory.CANCELLED, "The operation was cancelled.", False
    ),
    ErrorDefinition(
        "CONFLICT_DETECTED",
        ErrorCategory.CONFLICT,
        "The operation conflicts with the current resource state.",
        False,
    ),
    ErrorDefinition("INTERNAL_ERROR", ErrorCategory.INTERNAL, "An internal error occurred.", False),
)
ERROR_CATALOG: Mapping[str, ErrorDefinition] = MappingProxyType(
    {d.error_code: d for d in _DEFINITIONS}
)
FALLBACK_ERROR_CODE = "INTERNAL_ERROR"

# Versioned mapping internal exception -> public error code (matched through the MRO, so the most
# specific mapped class wins). ``CancelledError`` is matched by name to keep the domain free of
# asyncio. Anything else falls back to INTERNAL_ERROR.
EXCEPTION_MAPPING: Mapping[str, str] = MappingProxyType(
    {
        "ValueError": "VALIDATION_FAILED",
        "PermissionError": "AUTHORIZATION_DENIED",
        "LookupError": "RESOURCE_NOT_FOUND",
        "FileNotFoundError": "RESOURCE_NOT_FOUND",
        "TimeoutError": "TIMEOUT_EXCEEDED",
        "CancelledError": "CANCELLED_BY_REQUEST",
        "ConnectionError": "AI_BACKEND_UNAVAILABLE",
    }
)


def sanitize_details(raw: Mapping[str, Any] | None) -> dict[str, str | int | bool]:
    """Keep only allowlisted, non-denied keys with scalar values; sanitize strings."""
    safe: dict[str, str | int | bool] = {}
    for key, value in (raw or {}).items():
        if not isinstance(key, str) or _DENIED_KEY.search(key) or key not in DETAILS_ALLOWLIST:
            continue
        if isinstance(value, bool | int):
            safe[key] = value
        elif isinstance(value, str):
            safe[key] = _sanitize_text(value)
    return safe


def new_correlation_id() -> str:
    """Server-generated, opaque id: random only, never derived from tenant, route or host."""
    return "corr-" + secrets.token_urlsafe(18)


@dataclass(frozen=True)
class PublicError:
    """Immutable public error (ERRORS.md v1.0.0). Build through ``to_public_error``."""

    error_code: str
    category: ErrorCategory
    message: str
    retryable: bool
    correlation_id: str
    details: Mapping[str, str | int | bool] = field(default_factory=dict)
    schema_version: str = ERROR_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != ERROR_SCHEMA_VERSION:
            raise ValueError("unsupported error schema_version")
        if not isinstance(self.category, ErrorCategory):
            raise ValueError("category must be one of the 11 ErrorCategory values")
        definition = ERROR_CATALOG.get(self.error_code)
        if definition is None:
            raise ValueError("unknown error_code")
        if definition.category is not self.category:
            raise ValueError("category does not match the error_code")
        if self.message != definition.message:
            raise ValueError("message must be the catalog safe message")
        if self.retryable != definition.retryable:
            raise ValueError("retryable must follow the catalog (ADR-035)")
        if not CORRELATION_ID.match(self.correlation_id):
            raise ValueError("correlation_id must be 8..128 chars of [A-Za-z0-9_-]")
        if sanitize_details(self.details) != dict(self.details):
            raise ValueError("details must satisfy the allowlist and be sanitized")
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_code": self.error_code,
            "category": self.category.value,
            "message": self.message,
            "retryable": self.retryable,
            "correlation_id": self.correlation_id,
            "details": dict(self.details),
            "schema_version": self.schema_version,
        }


def error_code_for(exc: BaseException) -> str:
    """Map an internal exception to a public code via the versioned mapping (MRO order)."""
    for klass in type(exc).__mro__:
        code = EXCEPTION_MAPPING.get(klass.__name__)
        if code is not None:
            return code
    return FALLBACK_ERROR_CODE


def to_public_error(
    exc: BaseException,
    correlation_id: str | None = None,
    details: Mapping[str, Any] | None = None,
) -> PublicError:
    """Public error for ``exc``; the exception text is never read, ``details`` is caller-given."""
    definition = ERROR_CATALOG[error_code_for(exc)]
    return PublicError(
        error_code=definition.error_code,
        category=definition.category,
        message=definition.message,
        retryable=definition.retryable,
        correlation_id=correlation_id or new_correlation_id(),
        details=sanitize_details(details),
    )
