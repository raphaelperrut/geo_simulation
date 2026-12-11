"""GEO-1004 router audit on real PostgreSQL under runtime_role (runs only in CI)."""

import json
import os
import re
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import pytest

from contexts.ai.adapters.persistence.geo_1004_router_audit import RouterAuditRepository
from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import (
    EditCandidate,
    EditRoutingRequest,
    RoutedEdit,
    RoutingRecordPort,
    RoutingRefusal,
    route,
)
from contexts.ai.application.geo_1004_router_audit import RouterAuditRecord, RouterAuditService
from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.domain.capability_registry import Capability, CapabilityQuery
from contexts.ai.domain.routing import EDITOR_PRECONDITIONS, FallbackLimit
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = [
    pytest.mark.integration_database,
    pytest.mark.skipif(
        os.getenv("GEO0202_TEST_DATABASE") != "1",
        reason="NOT_EXECUTED: requires a dedicated PostGIS scaffold database",
    ),
]

RECORDS = RoutingRecordPort(compute_decision_hash, decision_from_record, check_stage)
HASH = "a" * 64


@pytest.fixture(scope="module")
def transactions() -> TransactionManager:
    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


def _cap(cid: str, backend: str, status: str = "PRODUCTION") -> Capability:
    return Capability(
        capability_manifest_id=cid,
        backend_id=backend,
        model_manifest_id=f"model-{cid}",
        supported_operations=("image.edit.v1",),
        supported_modalities=("TEXT", "MASK", "RASTER"),
        supports_mask=True,
        supports_scribble=False,
        supports_reference_images=False,
        maximum_pixels=4_000_000,
        required_vram_mb=8000,
        supported_dtypes=("bf16",),
        license_status="APPROVED",
        production_status=status,
        quality_profile="standard",
        timeout_profile="default",
        published_at="2026-12-11T00:00:00Z",
    )


def _reg(tenant: str, revision: str, eligible: bool = True) -> ModelRegistration:
    return ModelRegistration(
        tenant_id=tenant,
        model_id="Qwen/Qwen-Image-Edit-2511",
        schema_version="2.0.0",
        revision=revision,
        provider="Qwen",
        upstream_repository="https://huggingface.co/Qwen/Qwen-Image-Edit-2511",
        runtime_revision="rt",
        created_at="2026-12-11T00:00:00Z",
        checkpoint_hash=HASH if eligible else None,
        execution_eligible=eligible,
        allow_alternative=False,
    )


def _request(tenant: str) -> EditRoutingRequest:
    return EditRoutingRequest(
        tenant_id=tenant,
        query=CapabilityQuery(
            operation="image.edit.v1",
            tenant_id=tenant,
            license_status=("APPROVED",),
            production_status=("CANARY", "PRODUCTION"),
            required_vram_mb=16000,
            maximum_pixels=1_000_000,
            supported_modalities=("TEXT", "MASK"),
        ),
        fallback_limit=FallbackLimit("bundle-0001", 2),
        allow_fallback=True,
        editor_preconditions=dict.fromkeys(EDITOR_PRECONDITIONS, True),
        allowed_quality_profiles=("standard",),
        records=RECORDS,
    )


def _results(tenant: str) -> tuple[RoutedEdit, RoutingRefusal]:
    ok = EditCandidate(_cap("cap-a0000001", "BackendA"), _reg(tenant, "rev-a"), True)
    bad = EditCandidate(_cap("cap-d0000004", "BackendD"), _reg(tenant, "rev-d", False), True)
    routed = route(_request(tenant), [ok, bad])
    qwen = EditCandidate(
        _cap("cap-qwen0001", "Qwen", "EXPERIMENTAL"), _reg(tenant, "rev-q", False), True
    )
    refusal = route(_request(tenant), [qwen])
    assert isinstance(routed, RoutedEdit) and isinstance(refusal, RoutingRefusal)
    return routed, refusal


@pytest.mark.parametrize("key", ["local", "dev-local"])
def test_roundtrip_routed_and_refused(transactions: TransactionManager, key: str) -> None:
    tenant, project = f"t-{uuid4().hex}", f"p-{uuid4().hex}"
    routed, refusal = _results(tenant)
    repo = RouterAuditRepository(transactions, tenant_id=tenant, connection_tenant=key)
    service = RouterAuditService(repo, RECORDS)
    before = datetime.now(UTC) - timedelta(minutes=5)
    first = service.record(routed, project_id=project, correlation_id="corr-1")
    second = service.record(refusal, project_id=project, correlation_id="corr-2")
    stored = repo.list_by_project(project)
    assert {s.record.id for s in stored} == {first.id, second.id}
    by_id = {s.record.id: s for s in stored}
    assert by_id[first.id].record == first
    assert by_id[second.id].record == second
    assert first.outcome == "ROUTED" and second.outcome == "REFUSED"
    assert first.model_version == "rev-a" and second.model_version is None
    assert first.rejected_candidates[0].reason_codes
    assert isinstance(dict(first.parameters), dict)
    assert all(before < s.created_at <= datetime.now(UTC) + timedelta(minutes=5) for s in stored)
    other = RouterAuditRepository(transactions, tenant_id=f"o-{uuid4().hex}", connection_tenant=key)
    assert other.list_by_project(project) == []


def test_unknown_connection_tenant_is_rejected(transactions: TransactionManager) -> None:
    routed, _ = _results("tenant-x")
    record = RouterAuditService(_Null(), RECORDS).record(routed, project_id="p", correlation_id="c")
    repo = RouterAuditRepository(transactions, tenant_id="tenant-x", connection_tenant="nope")
    with pytest.raises(ValueError, match="Unknown PostgreSQL tenant"):
        repo.append(record)


class _Null:
    def append(self, record: RouterAuditRecord) -> None:
        return None


def _row(**over: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "id": _uuid7(),
        "tenant_id": f"t-{uuid4().hex}",
        "project_id": "p",
        "correlation_id": "c",
        "operation": "image.edit.v1",
        "schema_version": "1.0.0",
        "decision_hash": HASH,
        "outcome": "REFUSED",
        "candidate_order": [],
        "rejected_candidates": "[]",
        "fallback_history": [],
        "fallback_reason_codes": [],
        "refusal_reason_codes": ["NO_ELIGIBLE_CANDIDATE"],
        "parameters": "{}",
    }
    row.update(over)
    return row


def _uuid7() -> Any:
    from contexts.ai.application.geo_1004_router_audit import new_audit_id

    return new_audit_id()


_INSERT = (
    "INSERT INTO router_audit (id, tenant_id, project_id, correlation_id, operation, "
    "schema_version, decision_hash, outcome, candidate_order, rejected_candidates, "
    "fallback_history, fallback_reason_codes, refusal_reason_codes, parameters) VALUES "
    "(%(id)s, %(tenant_id)s, %(project_id)s, %(correlation_id)s, %(operation)s, "
    "%(schema_version)s, %(decision_hash)s, %(outcome)s, %(candidate_order)s::text[], "
    "%(rejected_candidates)s::jsonb, %(fallback_history)s::text[], "
    "%(fallback_reason_codes)s::text[], %(refusal_reason_codes)s::text[], %(parameters)s::jsonb)"
)


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE router_audit SET project_id = 'x' WHERE id = %s",
        "DELETE FROM router_audit WHERE id = %s",
    ],
)
def test_runtime_cannot_update_or_delete(transactions: TransactionManager, statement: str) -> None:
    from psycopg.errors import InsufficientPrivilege

    row = _row()
    with transactions.transaction("local") as connection:
        connection.execute(_INSERT, row)  # INSERT allowed
        with pytest.raises(InsufficientPrivilege), connection.transaction():
            connection.execute(statement, (row["id"],))
        assert connection.execute(  # SELECT allowed; row untouched
            "SELECT project_id FROM router_audit WHERE id = %s", (row["id"],)
        ).fetchone() == ("p",)


@pytest.mark.parametrize(
    "over",
    [
        {"decision_hash": "A" * 64},
        {"decision_hash": "a" * 63},
        {"project_id": "  "},
        {"correlation_id": ""},
        {"operation": "image.generate.v1"},
        {"outcome": "UNKNOWN"},
        {"parameters": json.dumps({"k": "x" * 17000})},
        {"parameters": "[]"},
        {"rejected_candidates": "{}"},
        {"refusal_reason_codes": []},
    ],
)
def test_checks_reject_invalid_rows(transactions: TransactionManager, over: dict[str, Any]) -> None:
    from psycopg.errors import CheckViolation

    with (
        transactions.transaction("local") as connection,
        pytest.raises(CheckViolation),
        connection.transaction(),
    ):
        connection.execute(_INSERT, _row(**over))


def test_schema_has_no_prompt_or_pixel_columns(transactions: TransactionManager) -> None:
    with transactions.transaction("local") as connection:
        columns = {
            name
            for (name,) in connection.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'tenant_local' AND table_name = 'router_audit'"
            ).fetchall()
        }
    assert {"decision_hash", "model_version", "parameters", "created_at", "outcome"} <= columns
    assert not any(re.search(r"prompt|pixel|image|credential|secret", c) for c in columns)
