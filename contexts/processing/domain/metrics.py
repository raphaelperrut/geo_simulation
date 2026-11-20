"""FOUND-0047: metric conventions (names, units, closed label set, tenant scope; ADR-034).

Pure domain, owned by Processing; AI and Storage consume it. Metric labels are a closed set of
low-cardinality ids (deny-by-default): ``tenant_id`` is mandatory, per-attempt and per-job ids
are span attributes (see ``tracing``) and never metric labels, to avoid cardinality explosion.
Samples carry the tenant they belong to; aggregating across tenants is not representable here.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType

from contexts.processing.domain.diagnostic_bundle import OPAQUE_ID

METRIC_SCHEMA_VERSION = "1.0.0"
METRIC_NAME = re.compile(r"^processing_[a-z][a-z0-9_]{2,62}$")
# Closed label set: tenant is mandatory; job/attempt ids are intentionally absent.
ALLOWED_LABELS = frozenset({"tenant_id", "workflow_id", "operation_id", "outcome"})
REQUIRED_LABELS = frozenset({"tenant_id"})
OUTCOMES = frozenset({"success", "failure", "timeout", "cancelled"})
_ID_LABELS = frozenset({"tenant_id", "workflow_id", "operation_id"})


class MetricKind(StrEnum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"


class Unit(StrEnum):
    COUNT = "1"
    SECONDS = "s"
    BYTES = "By"


def validate_labels(labels: Mapping[str, str]) -> Mapping[str, str]:
    """Deny-by-default: unknown label keys are rejected; tenant_id is required."""
    unknown = set(labels) - ALLOWED_LABELS
    if unknown:
        raise ValueError("label outside the closed metric schema: " + ", ".join(sorted(unknown)))
    if REQUIRED_LABELS - set(labels):
        raise ValueError("tenant_id label is required")
    for key, value in labels.items():
        if not isinstance(value, str):
            raise ValueError(f"invalid value for label {key}")
        if key in _ID_LABELS and not OPAQUE_ID.match(value):
            raise ValueError(f"{key} must be an opaque id")
        if key == "outcome" and value not in OUTCOMES:
            raise ValueError("invalid outcome")
    return MappingProxyType(dict(labels))


@dataclass(frozen=True)
class MetricDefinition:
    name: str
    kind: MetricKind
    unit: Unit

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not METRIC_NAME.match(self.name):
            raise ValueError("metric name must be snake_case with the processing_ prefix")
        if not isinstance(self.kind, MetricKind) or not isinstance(self.unit, Unit):
            raise ValueError("invalid metric kind or unit")
        if self.kind is MetricKind.COUNTER and not self.name.endswith("_total"):
            raise ValueError("counter names must end with _total")
        if self.unit is Unit.SECONDS and not self.name.endswith(("_seconds", "_total")):
            raise ValueError("duration metrics must be named in seconds")


@dataclass(frozen=True)
class MetricSample:
    definition: MetricDefinition
    value: float
    labels: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not isinstance(self.value, int | float):
            raise ValueError("metric value must be numeric")
        if self.value < 0 and self.definition.kind is not MetricKind.GAUGE:
            raise ValueError("only gauges may be negative")
        object.__setattr__(self, "labels", validate_labels(self.labels))

    @property
    def tenant_id(self) -> str:
        return self.labels["tenant_id"]


def sample_for(
    definition: MetricDefinition, value: float, tenant_id: str, **labels: str
) -> MetricSample:
    """Sample scoped to one tenant; extra labels still go through the closed schema."""
    return MetricSample(definition, value, {"tenant_id": tenant_id, **labels})
