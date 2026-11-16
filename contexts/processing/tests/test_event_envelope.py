"""FOUND-0026: event envelope, versioning, causation/correlation and scope."""

import copy
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from contexts.processing.domain.event_envelope import (
    DEFAULT_RETENTION_BY_CATEGORY,
    EVENT_CATEGORIES,
    EventEnvelope,
    assert_matches_outbox,
    assert_matches_workflow_run,
    reconstruct_chain,
)
from contexts.processing.domain.unit_of_work import OutboxMessage, OutboxRecord
from contexts.processing.domain.workflow_run import WorkflowRun

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
SHARED = (
    Path(__file__).resolve().parents[3]
    / "platform/contracts-kernel/contracts-public/schemas/event-envelope.schema.json"
)
NOW = datetime(2026, 11, 16, tzinfo=UTC)
CONTRACT = "found_0026_definir_envelope_de_eventos_e_correlacao_persistence.json"


def uid(n: int) -> UUID:
    return UUID(f"00000000-0000-7000-8000-{n:012d}")


def run(tenant: int = 2) -> WorkflowRun:
    return WorkflowRun(
        uid(1),
        uid(tenant),
        uid(3),
        uid(4),
        "PENDING",
        "idem-key-1",
        "corr-00000001",
        uid(9),
        NOW,
        NOW,
    )


def root(category: str = "IntegrationEvent", **kw: Any) -> EventEnvelope:
    base: dict[str, Any] = dict(
        event_id="evt-00000001",
        event_category=category,
        event_type="workflow_run.created",
        event_version="1.0.0",
        tenant_id=str(uid(2)),
        organization_id=str(uid(3)),
        project_id=str(uid(4)),
        aggregate_id=str(uid(1)),
        aggregate_version=1,
        occurred_at=NOW,
        correlation_id="corr-00000001",
        causation_id=None,
        actor_id=str(uid(9)),
        payload={"state": "PENDING"},
    )
    base.update(kw)
    return EventEnvelope(**base)


def chain(category: str) -> list[EventEnvelope]:
    a = root(category)
    b = a.caused_by("evt-00000002", "x.b", "1.0.0", 2, NOW + timedelta(seconds=1), {})
    c = b.caused_by("evt-00000003", "x.c", "1.1.0", 3, NOW + timedelta(seconds=2), {})
    return [a, b, c]


def validator() -> Draft202012Validator:
    reg: Registry = Registry()
    doc = json.loads(SHARED.read_text())
    reg = reg.with_resource(doc["$id"], Resource.from_contents(doc))
    schema = json.loads((PUBLIC / CONTRACT).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=reg, format_checker=FormatChecker())


def valid() -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0026.json").read_text())
    return data


def test_examples_and_reuse_by_ref() -> None:
    v = validator()
    assert not list(v.iter_errors(valid()))
    invalid = json.loads((PUBLIC / "examples/invalid/found-0026.json").read_text())
    assert len(list(v.iter_errors(invalid))) >= 5
    raw = (PUBLIC / CONTRACT).read_text()
    assert "event-envelope.schema.json" in raw
    assert '"event_category"' in raw and '"enum"' not in raw  # categories reused, not redefined


@pytest.mark.parametrize(
    "fn",
    [
        lambda d: d["envelope"].update(event_version="1.0"),
        lambda d: d["envelope"].update(payload_schema_version="v1"),
        lambda d: d["envelope"].pop("payload_schema_version"),
        lambda d: d["envelope"].update(event_category="Other"),
        lambda d: d["envelope"].update(project_id=None),
        lambda d: d["envelope"].update(organization_id=None),
        lambda d: d["envelope"].update(event_category="AuditEvent", retention_class="project"),
        lambda d: d["envelope"].pop("correlation_id"),
        lambda d: d["envelope"].update(extra=1),
        lambda d: d["workflow_scope"].update(tenant_id="x"),
        lambda d: d["outbox_mapping"].pop("trace_id"),
        lambda d: d.pop("workflow_scope"),
    ],
)
def test_contract_rejects(fn: Any) -> None:
    data = copy.deepcopy(valid())
    fn(data)
    assert list(validator().iter_errors(data))


def test_categories_and_retention() -> None:
    assert {
        "DomainEvent",
        "IntegrationEvent",
        "TaskMessage",
        "ProgressEvent",
        "AuditEvent",
    } == EVENT_CATEGORIES
    assert set(DEFAULT_RETENTION_BY_CATEGORY) == EVENT_CATEGORIES
    assert root("AuditEvent").retention_class == "audit"
    with pytest.raises(ValueError, match="category"):
        root("Other")
    with pytest.raises(ValueError, match="AuditEvent retention"):
        root("AuditEvent", retention_class="project")


def test_versioning_and_time() -> None:
    with pytest.raises(ValueError, match="semver"):
        root(event_version="v1")
    with pytest.raises(ValueError, match="semver"):
        root(payload_schema_version="1")
    with pytest.raises(ValueError, match="timezone"):
        root(occurred_at=datetime(2026, 11, 16))
    with pytest.raises(ValueError, match="precede"):
        root(published_at=NOW - timedelta(seconds=1))
    assert root().published_at is None
    assert root().published(NOW).published_at == NOW
    with pytest.raises(ValueError, match="already"):
        root().published(NOW).published(NOW)


def test_scope_required_for_integration_only() -> None:
    with pytest.raises(ValueError, match="scope"):
        root(project_id=None)
    assert root("DomainEvent", project_id=None, organization_id=None).project_id is None


def test_audit_event_redacted() -> None:
    with pytest.raises(ValueError, match="redacted"):
        root("AuditEvent", payload={"change": {"api_key": "x"}})
    assert root("AuditEvent", payload={"change": "role"}).event_category == "AuditEvent"


@pytest.mark.parametrize("category", sorted(EVENT_CATEGORIES))
def test_chain_reconstruction_per_category(category: str) -> None:
    events = chain(category)
    assert [e.event_id for e in reconstruct_chain(list(reversed(events)))] == [
        "evt-00000001",
        "evt-00000002",
        "evt-00000003",
    ]
    assert events[1].causation_id == events[0].event_id
    assert {e.correlation_id for e in events} == {"corr-00000001"}
    assert events[2].event_version == "1.1.0"


def test_chain_rejects_broken_chains() -> None:
    a, b, c = chain("DomainEvent")
    with pytest.raises(ValueError, match="outside"):
        reconstruct_chain([a, c])
    with pytest.raises(ValueError, match="duplicate"):
        reconstruct_chain([a, a])
    with pytest.raises(ValueError, match="root"):
        reconstruct_chain([b, c])
    fork = b.caused_by("evt-00000009", "x.f", "1.0.0", 3, NOW, {})
    fork = EventEnvelope(**{**fork.__dict__, "causation_id": a.event_id})
    with pytest.raises(ValueError, match="forks"):
        reconstruct_chain([a, b, fork])
    other = EventEnvelope(**{**c.__dict__, "correlation_id": "corr-99999999"})
    with pytest.raises(ValueError, match="share"):
        reconstruct_chain([a, b, other])
    with pytest.raises(ValueError, match="itself"):
        root(causation_id="evt-00000001")


def test_matches_workflow_run_scope() -> None:
    assert_matches_workflow_run(root(), run())
    with pytest.raises(ValueError, match="tenant"):
        assert_matches_workflow_run(root(), run(tenant=5))
    with pytest.raises(ValueError, match="correlation"):
        assert_matches_workflow_run(root(correlation_id="corr-other-1"), run())
    with pytest.raises(ValueError, match="project"):
        assert_matches_workflow_run(root(project_id=str(uid(8))), run())


def test_maps_onto_existing_outbox_record() -> None:
    env = root()
    msg = OutboxMessage(
        uid(20), uid(2), "WorkflowRun", uid(1), env.event_type, "1.0.0", "{}", NOW, "idem-key-1"
    )
    rec = OutboxRecord(msg, "PENDING", 0, 5, NOW, env.correlation_id, "trace-1")
    assert_matches_outbox(env, rec)
    bad = OutboxRecord(msg, "PENDING", 0, 5, NOW, "corr-other-1", "trace-1")
    with pytest.raises(ValueError, match="correlation"):
        assert_matches_outbox(env, bad)
