"""FOUND-0047: trace context propagation (workflow/operation/job/attempt/tenant; ADR-034).

Pure domain, owned by Processing; AI and Storage consume it (they do not write here). A trace
context carries only opaque ids, with ``tenant_id`` mandatory: a context without explicit tenant
is invalid, and a child context can never change tenant. ``correlation_id`` is the one of the
FOUND-0026 envelope. Propagation carriers have a closed key set (deny-by-default): unknown keys
are rejected, never copied. Span attributes are limited to the same closed set of ids.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from contexts.processing.domain.diagnostic_bundle import OPAQUE_ID
from contexts.processing.domain.event_envelope import EventEnvelope

TRACE_SCHEMA_VERSION = "1.0.0"
# Closed carrier schema; anything else (payload, headers, free-form baggage) is rejected.
CARRIER_KEYS = frozenset(
    {"tenant_id", "correlation_id", "workflow_id", "operation_id", "job_id", "attempt_id"}
)
REQUIRED_KEYS = frozenset({"tenant_id", "correlation_id"})
# Hierarchy: an inner id is only valid when every outer id is present.
HIERARCHY = ("workflow_id", "operation_id", "job_id", "attempt_id")


def _require_opaque(value: str | None, name: str) -> None:
    if not isinstance(value, str) or not OPAQUE_ID.match(value):
        raise ValueError(f"{name} must be an opaque id")


@dataclass(frozen=True)
class TraceContext:
    tenant_id: str
    correlation_id: str
    workflow_id: str | None = None
    operation_id: str | None = None
    job_id: str | None = None
    attempt_id: str | None = None

    def __post_init__(self) -> None:
        _require_opaque(self.tenant_id, "tenant_id")
        _require_opaque(self.correlation_id, "correlation_id")
        if self.tenant_id in self.correlation_id or self.correlation_id in self.tenant_id:
            raise ValueError("correlation_id must not be derived from tenant_id")
        missing_outer = False
        for name in HIERARCHY:
            value = getattr(self, name)
            if value is None:
                missing_outer = True
                continue
            _require_opaque(value, name)
            if missing_outer:
                raise ValueError(f"{name} requires every outer id of the hierarchy")

    def to_carrier(self) -> Mapping[str, str]:
        """Closed propagation carrier; only the ids that are set."""
        carrier = {"tenant_id": self.tenant_id, "correlation_id": self.correlation_id}
        for name in HIERARCHY:
            value = getattr(self, name)
            if value is not None:
                carrier[name] = value
        return MappingProxyType(carrier)

    def span_attributes(self) -> Mapping[str, str]:
        """Span attributes: the carrier plus the schema version; never payload or free text."""
        return MappingProxyType({**self.to_carrier(), "trace_schema_version": TRACE_SCHEMA_VERSION})

    def child(self, level: str, value: str) -> "TraceContext":
        """Next level of the hierarchy; tenant and correlation are inherited, never replaced."""
        if level not in HIERARCHY:
            raise ValueError("unknown trace level")
        if getattr(self, level) is not None:
            raise ValueError(f"{level} is already set; contexts are immutable")
        ids = {name: getattr(self, name) for name in HIERARCHY}
        ids[level] = value
        return TraceContext(self.tenant_id, self.correlation_id, **ids)


def from_envelope(envelope: EventEnvelope, workflow_id: str | None = None) -> TraceContext:
    """Root context correlated with an envelope: tenant and correlation are inherited."""
    return TraceContext(envelope.tenant_id, envelope.correlation_id, workflow_id=workflow_id)


def from_carrier(carrier: Mapping[str, str], expected_tenant_id: str) -> TraceContext:
    """Extract a context from a carrier, deny-by-default and tenant-scoped.

    Unknown keys are rejected; a carrier from another tenant is rejected, never adopted.
    """
    unknown = set(carrier) - CARRIER_KEYS
    if unknown:
        raise ValueError("key outside the closed carrier schema: " + ", ".join(sorted(unknown)))
    missing = REQUIRED_KEYS - set(carrier)
    if missing:
        raise ValueError("carrier misses required keys: " + ", ".join(sorted(missing)))
    _require_opaque(expected_tenant_id, "expected_tenant_id")
    if carrier["tenant_id"] != expected_tenant_id:
        raise ValueError("carrier tenant does not match the expected tenant")
    return TraceContext(**dict(carrier))
