"""FOUND-0047: trace propagation and metric conventions (ids, tenant scope, closed schemas)."""

import dataclasses
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from contexts.processing.domain.event_envelope import EventEnvelope
from contexts.processing.domain.metrics import (
    ALLOWED_LABELS,
    MetricDefinition,
    MetricKind,
    MetricSample,
    Unit,
    sample_for,
)
from contexts.processing.domain.tracing import (
    CARRIER_KEYS,
    TraceContext,
    from_carrier,
    from_envelope,
)

pytestmark = pytest.mark.contract_api

NOW = datetime(2026, 11, 20, tzinfo=UTC)
TENANT_A = "00000000-0000-7000-8000-00000000000a"
TENANT_B = "00000000-0000-7000-8000-00000000000b"
RUNS = MetricDefinition("processing_jobs_total", MetricKind.COUNTER, Unit.COUNT)
LATENCY = MetricDefinition("processing_job_duration_seconds", MetricKind.HISTOGRAM, Unit.SECONDS)


def envelope(tenant: str = TENANT_A) -> EventEnvelope:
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
        correlation_id=str(uuid4()),
        causation_id=None,
        actor_id="actor-0001",
        payload={},
    )


def full_context() -> TraceContext:
    root = from_envelope(envelope(), workflow_id="wf-00000001")
    return (
        root.child("operation_id", "op-00000001")
        .child("job_id", "job-0001")
        .child("attempt_id", "att-0001")
    )


def test_ids_propagate_through_the_whole_hierarchy() -> None:
    ctx = full_context()
    carrier = ctx.to_carrier()
    assert set(carrier) == CARRIER_KEYS
    assert carrier["tenant_id"] == TENANT_A
    assert carrier["attempt_id"] == "att-0001"
    assert from_carrier(carrier, TENANT_A) == ctx
    assert ctx.span_attributes()["job_id"] == "job-0001"


def test_root_context_inherits_envelope_tenant_and_correlation() -> None:
    env = envelope()
    ctx = from_envelope(env)
    assert (ctx.tenant_id, ctx.correlation_id) == (env.tenant_id, env.correlation_id)


def test_tenant_is_mandatory_and_never_replaced() -> None:
    with pytest.raises(ValueError, match="tenant_id"):
        TraceContext(tenant_id="", correlation_id=str(uuid4()))
    child = full_context()
    assert child.tenant_id == TENANT_A
    with pytest.raises(ValueError, match="already set"):
        child.child("job_id", "job-0002")


def test_carrier_from_another_tenant_is_rejected() -> None:
    carrier = dict(full_context().to_carrier())
    with pytest.raises(ValueError, match="tenant does not match"):
        from_carrier(carrier, TENANT_B)


@pytest.mark.parametrize("bad", ["payload", "baggage", "authorization", "tenant"])
def test_carrier_schema_is_closed(bad: str) -> None:
    carrier = {**full_context().to_carrier(), bad: "x"}
    with pytest.raises(ValueError, match="closed carrier schema"):
        from_carrier(carrier, TENANT_A)


def test_carrier_requires_tenant_and_correlation() -> None:
    with pytest.raises(ValueError, match="required keys"):
        from_carrier({"tenant_id": TENANT_A}, TENANT_A)


def test_inner_id_requires_outer_ids_and_ids_are_opaque() -> None:
    cid = str(uuid4())
    with pytest.raises(ValueError, match="outer id"):
        TraceContext(TENANT_A, cid, job_id="job-0001")
    with pytest.raises(ValueError, match="opaque"):
        TraceContext(TENANT_A, cid, workflow_id="has space/secret=1")
    with pytest.raises(ValueError, match="derived"):
        TraceContext(TENANT_A, TENANT_A)
    with pytest.raises(ValueError, match="unknown trace level"):
        full_context().child("tenant_id", TENANT_B)


def test_context_is_immutable() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        full_context().tenant_id = TENANT_B  # type: ignore[misc]


def test_metric_labels_are_closed_and_tenant_scoped() -> None:
    assert "job_id" not in ALLOWED_LABELS and "attempt_id" not in ALLOWED_LABELS
    sample = sample_for(RUNS, 1, TENANT_A, workflow_id="wf-00000001", outcome="success")
    assert sample.tenant_id == TENANT_A
    for bad in ({"job_id": "job-0001"}, {"attempt_id": "att-0001"}, {"payload": "x"}):
        with pytest.raises(ValueError, match="closed metric schema"):
            MetricSample(RUNS, 1, {"tenant_id": TENANT_A, **bad})
    with pytest.raises(ValueError, match="tenant_id label is required"):
        MetricSample(RUNS, 1, {"outcome": "success"})
    with pytest.raises(ValueError, match="opaque"):
        sample_for(RUNS, 1, "not an id!")
    with pytest.raises(ValueError, match="outcome"):
        sample_for(RUNS, 1, TENANT_A, outcome="whatever")


def test_metric_naming_and_value_conventions() -> None:
    assert LATENCY.unit is Unit.SECONDS
    for name in ("jobs_total", "processing_Jobs", "processing_jobs"):
        with pytest.raises(ValueError):
            MetricDefinition(name, MetricKind.COUNTER, Unit.COUNT)
    with pytest.raises(ValueError, match="seconds"):
        MetricDefinition("processing_job_duration", MetricKind.HISTOGRAM, Unit.SECONDS)
    with pytest.raises(ValueError, match="negative"):
        sample_for(RUNS, -1, TENANT_A)
    with pytest.raises(ValueError, match="numeric"):
        sample_for(RUNS, True, TENANT_A)
    gauge = MetricDefinition("processing_queue_depth", MetricKind.GAUGE, Unit.COUNT)
    assert sample_for(gauge, -1, TENANT_A).value == -1
    with pytest.raises(dataclasses.FrozenInstanceError):
        sample_for(RUNS, 1, TENANT_A).value = 2  # type: ignore[misc]
