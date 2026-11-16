"""FOUND-0026: event envelope, versioning, causation/correlation and scope for Processing.

Formalizes versioning/correlation/scope over what the FOUND-0018 outbox already transports; it does
not create outbox, dispatcher or retry. Pure domain: ``published_at`` is set by the outbox
publisher (``mark_published``), never by this module.
"""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, Literal

from contexts.processing.domain.unit_of_work import OutboxRecord, _require_aware
from contexts.processing.domain.workflow_run import WorkflowRun

EventCategory = Literal[
    "DomainEvent", "IntegrationEvent", "TaskMessage", "ProgressEvent", "AuditEvent"
]
# Categories are not interchangeable (EVENTS.md): each has its own schema, transport and retention.
EVENT_CATEGORIES = frozenset(
    {"DomainEvent", "IntegrationEvent", "TaskMessage", "ProgressEvent", "AuditEvent"}
)
RETENTION_CLASSES = frozenset(
    {"ephemeral", "project", "audit", "legal_hold", "benchmark", "model_cache"}
)
# Default retention_class per category; actual TTLs stay configuration (FOUND-0024).
DEFAULT_RETENTION_BY_CATEGORY: Mapping[str, str] = {
    "DomainEvent": "project",
    "IntegrationEvent": "project",
    "TaskMessage": "ephemeral",
    "ProgressEvent": "ephemeral",
    "AuditEvent": "audit",
}
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
ENVELOPE_SCHEMA_VERSION = "1.0.0"
ID_MIN_LENGTH = 8
ID_MAX_LENGTH = 128
_SECRET_KEY = re.compile(
    r"(secret|password|passwd|token|authorization|api[_-]?key|credential|cookie|private[_-]?key)",
    re.IGNORECASE,
)


def _require_id(value: str, name: str) -> None:
    if not ID_MIN_LENGTH <= len(value) <= ID_MAX_LENGTH:
        raise ValueError(f"{name} length must be within {ID_MIN_LENGTH}..{ID_MAX_LENGTH}")


def _require_semver(value: str, name: str) -> None:
    if not SEMVER.match(value):
        raise ValueError(f"{name} must be semver MAJOR.MINOR.PATCH")


def _find_secret_keys(value: object, path: str = "payload") -> list[str]:
    found: list[str] = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            here = f"{path}.{key}"
            if _SECRET_KEY.search(str(key)):
                found.append(here)
            found.extend(_find_secret_keys(item, here))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(_find_secret_keys(item, f"{path}[{index}]"))
    return found


@dataclass(frozen=True)
class EventEnvelope:
    """Immutable envelope (event-envelope.schema.json v1.0.0) owned by Processing."""

    event_id: str
    event_category: EventCategory
    event_type: str
    event_version: str
    tenant_id: str
    organization_id: str | None
    project_id: str | None
    aggregate_id: str
    aggregate_version: int
    occurred_at: datetime
    correlation_id: str
    causation_id: str | None
    actor_id: str
    payload: Mapping[str, Any]
    payload_schema_version: str = "1.0.0"
    retention_class: str = ""
    published_at: datetime | None = None
    schema_version: str = ENVELOPE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != ENVELOPE_SCHEMA_VERSION:
            raise ValueError("unsupported envelope schema_version")
        if self.event_category not in EVENT_CATEGORIES:
            raise ValueError("event_category must be one of the 5 non-interchangeable categories")
        if not self.retention_class:
            object.__setattr__(
                self, "retention_class", DEFAULT_RETENTION_BY_CATEGORY[self.event_category]
            )
        if self.retention_class not in RETENTION_CLASSES:
            raise ValueError("invalid retention_class")
        if self.event_category == "AuditEvent" and self.retention_class != "audit":
            raise ValueError("AuditEvent retention_class must be audit")
        if not self.event_type.strip():
            raise ValueError("event_type must not be blank")
        _require_semver(self.event_version, "event_version")
        _require_semver(self.payload_schema_version, "payload_schema_version")
        for name in ("event_id", "tenant_id", "aggregate_id", "correlation_id", "actor_id"):
            _require_id(getattr(self, name), name)
        if self.causation_id is not None:
            _require_id(self.causation_id, "causation_id")
            if self.causation_id == self.event_id:
                raise ValueError("an event cannot cause itself")
        if self.aggregate_version < 0:
            raise ValueError("aggregate_version must not be negative")
        _require_aware(self.occurred_at, "occurred_at")
        if self.published_at is not None:
            _require_aware(self.published_at, "published_at")
            if self.published_at < self.occurred_at:
                raise ValueError("published_at must not precede occurred_at")
        if self.event_category == "IntegrationEvent" and not (
            self.organization_id and self.project_id
        ):
            raise ValueError("IntegrationEvent requires tenant, organization and project scope")
        if self.event_category == "AuditEvent":
            leaks = _find_secret_keys(self.payload)
            if leaks:
                raise ValueError(
                    "AuditEvent payload must be redacted; secret-like keys: " + ", ".join(leaks)
                )

    def caused_by(
        self,
        event_id: str,
        event_type: str,
        event_version: str,
        aggregate_version: int,
        occurred_at: datetime,
        payload: Mapping[str, Any],
        event_category: EventCategory | None = None,
        actor_id: str | None = None,
    ) -> "EventEnvelope":
        """Successor: causation_id = this event_id; correlation_id/scope propagated unchanged."""
        category = event_category or self.event_category
        return EventEnvelope(
            event_id=event_id,
            event_category=category,
            event_type=event_type,
            event_version=event_version,
            tenant_id=self.tenant_id,
            organization_id=self.organization_id,
            project_id=self.project_id,
            aggregate_id=self.aggregate_id,
            aggregate_version=aggregate_version,
            occurred_at=occurred_at,
            correlation_id=self.correlation_id,
            causation_id=self.event_id,
            actor_id=actor_id or self.actor_id,
            payload=payload,
            retention_class=DEFAULT_RETENTION_BY_CATEGORY[category],
        )

    def published(self, published_at: datetime) -> "EventEnvelope":
        """Called with the publisher timestamp (same instant as ``OutboxRecord.published``)."""
        if self.published_at is not None:
            raise ValueError("event already published")
        return replace(self, published_at=published_at)


def assert_matches_workflow_run(envelope: EventEnvelope, run: WorkflowRun) -> None:
    """Envelope scope and correlation must equal the owning WorkflowRun (no cross-tenant events)."""
    if envelope.tenant_id != str(run.tenant_id):
        raise ValueError("envelope tenant_id differs from WorkflowRun")
    if envelope.organization_id is not None and envelope.organization_id != str(
        run.organization_id
    ):
        raise ValueError("envelope organization_id differs from WorkflowRun")
    run_project = str(run.project_id) if run.project_id is not None else None
    if envelope.project_id is not None and envelope.project_id != run_project:
        raise ValueError("envelope project_id differs from WorkflowRun")
    if envelope.correlation_id != run.correlation_id:
        raise ValueError("envelope correlation_id differs from WorkflowRun")


def assert_matches_outbox(envelope: EventEnvelope, record: OutboxRecord) -> None:
    """Envelope maps onto the existing OutboxRecord without redefining its fields."""
    message = record.message
    if str(message.tenant_id) != envelope.tenant_id:
        raise ValueError("outbox tenant_id differs from envelope")
    if record.correlation_id != envelope.correlation_id:
        raise ValueError("outbox correlation_id differs from envelope")
    if message.event_type != envelope.event_type:
        raise ValueError("outbox event_type differs from envelope")
    if message.occurred_at != envelope.occurred_at:
        raise ValueError("outbox occurred_at differs from envelope")


def reconstruct_chain(events: Sequence[EventEnvelope]) -> list[EventEnvelope]:
    """Order events root-first by causation_id; one tenant and correlation per chain."""
    if not events:
        return []
    ids = [e.event_id for e in events]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate event_id in chain")
    if len({(e.tenant_id, e.correlation_id) for e in events}) != 1:
        raise ValueError("chain must share tenant and correlation_id")
    roots = [e for e in events if e.causation_id is None]
    if len(roots) != 1:
        raise ValueError("chain must have exactly one root")
    children: dict[str, EventEnvelope] = {}
    for event in events:
        if event.causation_id is None:
            continue
        if event.causation_id not in ids:
            raise ValueError("causation_id references an event outside the chain")
        if event.causation_id in children:
            raise ValueError("causation chain forks")
        children[event.causation_id] = event
    ordered = [roots[0]]
    while ordered[-1].event_id in children:
        ordered.append(children[ordered[-1].event_id])
    if len(ordered) != len(events):
        raise ValueError("causation chain is cyclic or disconnected")
    return ordered
