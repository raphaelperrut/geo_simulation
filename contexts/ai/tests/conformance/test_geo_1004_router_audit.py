"""GEO-1004 offline conformance: RoutedEdit/RoutingRefusal -> audit record, no PostgreSQL."""

import re
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from uuid import UUID

import pytest

from contexts.ai.adapters.persistence.geo_1004_router_audit import RouterAuditRepository
from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import (
    OPERATION,
    SCHEMA_VERSION,
    EditCandidate,
    EditRoutingRequest,
    RoutedEdit,
    RoutingRecordPort,
    RoutingRefusal,
    fall_back,
    route,
)
from contexts.ai.application.geo_1004_router_audit import (
    PARAMETER_ALLOWLIST,
    RouterAuditRecord,
    RouterAuditService,
    new_audit_id,
    project_refusal,
    project_routed,
)
from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.domain.capability_registry import Capability, CapabilityQuery
from contexts.ai.domain.routing import EDITOR_PRECONDITIONS, FallbackLimit

pytestmark = pytest.mark.ai_conformance

TENANT = "tenant-0001"
HASH = "a" * 64
RECORDS = RoutingRecordPort(compute_decision_hash, decision_from_record, check_stage)
SQL = Path(__file__).resolve().parents[4] / "migrations/bootstrap/0014_geo_1004_router_audit.sql"


def _cap(cid: str, backend: str = "ImageEditBackend", status: str = "PRODUCTION") -> Capability:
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


def _reg(revision: str = "rev-0001", eligible: bool = True) -> ModelRegistration:
    return ModelRegistration(
        tenant_id=TENANT,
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


def _request(allow: bool = True, max_fallbacks: int = 2) -> EditRoutingRequest:
    return EditRoutingRequest(
        tenant_id=TENANT,
        query=CapabilityQuery(
            operation="image.edit.v1",
            tenant_id=TENANT,
            license_status=("APPROVED",),
            production_status=("CANARY", "PRODUCTION"),
            required_vram_mb=16000,
            maximum_pixels=1_000_000,
            supported_modalities=("TEXT", "MASK"),
        ),
        fallback_limit=FallbackLimit("bundle-0001", max_fallbacks),
        allow_fallback=allow,
        editor_preconditions=dict.fromkeys(EDITOR_PRECONDITIONS, True),
        allowed_quality_profiles=("standard",),
        records=RECORDS,
    )


def _pool() -> list[EditCandidate]:
    bad = EditCandidate(_cap("cap-d0000004", "BackendD"), _reg(eligible=False), True)
    return [
        EditCandidate(_cap("cap-a0000001", "BackendA"), _reg("rev-a"), True),
        EditCandidate(_cap("cap-b0000002", "BackendB"), _reg("rev-b"), True),
        bad,
    ]


def _routed() -> RoutedEdit:
    result = route(_request(), _pool())
    assert isinstance(result, RoutedEdit)
    return result


def _refusal() -> RoutingRefusal:
    qwen = EditCandidate(_cap("cap-qwen0001", status="EXPERIMENTAL"), _reg(eligible=False), True)
    result = route(_request(), [qwen])
    assert isinstance(result, RoutingRefusal)
    return result


def _kwargs() -> dict[str, object]:
    return {"project_id": "proj-1", "correlation_id": "corr-1", "audit_id": new_audit_id()}


def test_routed_projection_field_by_field() -> None:
    routed = _routed()
    before = (routed.decision, routed.admission.copy())
    record = project_routed(routed, RECORDS, **_kwargs())  # type: ignore[arg-type]
    d, body = routed.decision, routed.admission["decision"]
    assert record.outcome == "ROUTED"
    assert (record.tenant_id, record.project_id, record.correlation_id) == (
        TENANT,
        "proj-1",
        "corr-1",
    )
    assert (record.operation, record.schema_version) == (OPERATION, SCHEMA_VERSION)
    assert (record.operation, record.schema_version) == ("image.edit.v1", "1.0.0")
    assert record.decision_hash == d.decision_hash == compute_decision_hash(body)
    assert record.selected_candidate == d.selected_candidate == "cap-a0000001"
    assert record.effective_backend_id == d.effective_backend_id
    assert record.effective_model_manifest_id == body["effective_model_manifest_id"]
    assert record.effective_model_manifest_id == "model-cap-a0000001"
    assert record.model_version == "rev-a"  # ModelRegistration.revision of the effective model
    assert record.candidate_order == d.candidate_order
    assert record.rejected_candidates == d.rejected_candidates
    assert record.rejected_candidates[0].candidate_id == "cap-d0000004"
    assert record.rejected_candidates[0].reason_codes
    assert (record.allow_fallback, record.maximum_fallbacks) == (True, 2)
    assert record.fallback_history == () and record.fallback_reason_codes == ()
    assert record.refusal_reason_codes == ()
    assert set(record.parameters) <= PARAMETER_ALLOWLIST
    assert record.parameters["stage"] == "editor"
    assert record.parameters["prompt_bundle_id"] == "bundle-0001"
    assert record.id.version == 7
    assert (routed.decision, routed.admission) == before  # contracts are not mutated


def test_fallback_is_recorded_with_history_and_reasons() -> None:
    result = fall_back(_routed(), "BACKEND_TIMEOUT")
    assert isinstance(result, RoutedEdit)
    record = project_routed(result, RECORDS, **_kwargs())  # type: ignore[arg-type]
    assert record.selected_candidate == "cap-b0000002"
    assert record.model_version == "rev-b"
    assert record.fallback_history == ("cap-b0000002",)
    assert record.fallback_reason_codes == ("BACKEND_TIMEOUT",)


def test_refusal_projection_field_by_field() -> None:
    refusal = _refusal()
    record = project_refusal(refusal, RECORDS, **_kwargs())  # type: ignore[arg-type]
    assert record.outcome == "REFUSED"
    assert (record.tenant_id, record.operation, record.schema_version) == (
        TENANT,
        OPERATION,
        SCHEMA_VERSION,
    )
    assert record.decision_hash == refusal.refusal_hash
    assert record.refusal_reason_codes == refusal.reason_codes == ("NO_ELIGIBLE_CANDIDATE",)
    assert record.rejected_candidates == refusal.rejected_candidates
    assert record.rejected_candidates[0].reason_codes
    assert record.selected_candidate is None
    assert record.effective_backend_id is None and record.effective_model_manifest_id is None
    assert record.model_version is None
    assert record.candidate_order == () and record.fallback_history == ()
    assert record.allow_fallback is None and record.maximum_fallbacks is None
    assert dict(record.parameters) == {"stage": "editor"}


def test_hash_must_cover_full_canonical_payload() -> None:
    refusal = _refusal()
    tampered = replace(refusal, reason_codes=("OTHER",))
    with pytest.raises(ValueError, match="refusal_hash"):
        project_refusal(tampered, RECORDS, **_kwargs())  # type: ignore[arg-type]
    routed = _routed()
    routed.admission["decision"]["maximum_fallbacks"] = 1
    with pytest.raises(ValueError, match="decision_hash"):
        project_routed(routed, RECORDS, **_kwargs())  # type: ignore[arg-type]


def test_record_invariants_and_parameter_allowlist() -> None:
    record = project_refusal(_refusal(), RECORDS, **_kwargs())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="allowlist"):
        replace(record, parameters={"prompt": "x"})
    with pytest.raises(ValueError, match="scalars"):
        replace(record, parameters={"stage": None})  # type: ignore[dict-item]
    with pytest.raises(ValueError, match="sha256"):
        replace(record, decision_hash="A" * 64)
    with pytest.raises(ValueError, match="blank"):
        replace(record, project_id=" ")
    with pytest.raises(ValueError, match="REFUSED"):
        replace(record, refusal_reason_codes=())
    with pytest.raises(ValueError, match="UUIDv7"):
        replace(record, id=UUID(int=1))


class _Sink:
    def __init__(self) -> None:
        self.records: list[RouterAuditRecord] = []

    def append(self, record: RouterAuditRecord) -> None:
        self.records.append(record)


def test_service_appends_both_outcomes_through_the_port() -> None:
    sink = _Sink()
    ids = iter([new_audit_id(), new_audit_id()])
    service = RouterAuditService(sink, RECORDS, new_id=lambda: next(ids))
    first = service.record(_routed(), project_id="p", correlation_id="c1")
    second = service.record(_refusal(), project_id="p", correlation_id="c2")
    assert sink.records == [first, second]
    assert (first.outcome, second.outcome) == ("ROUTED", "REFUSED")


def test_service_never_stores_when_projection_fails() -> None:
    sink = _Sink()
    service = RouterAuditService(sink, RECORDS)
    with pytest.raises(ValueError):
        service.record(
            replace(_refusal(), refusal_hash="b" * 64), project_id="p", correlation_id="c"
        )
    assert sink.records == []


class _Connection:
    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []

    def execute(self, query: str, params: object = None) -> "_Connection":
        self.calls.append((query, params))
        return self


class _Transactions:
    def __init__(self) -> None:
        self.connection = _Connection()
        self.tenants: list[str] = []

    @contextmanager
    def transaction(self, tenant: str):  # type: ignore[no-untyped-def]
        self.tenants.append(tenant)
        yield self.connection


@pytest.mark.parametrize("key", ["local", "dev-local"])
def test_repository_is_insert_only_and_tenant_scoped(key: str) -> None:
    tx = _Transactions()
    record = project_refusal(_refusal(), RECORDS, **_kwargs())  # type: ignore[arg-type]
    RouterAuditRepository(tx, tenant_id=TENANT, connection_tenant=key).append(record)
    assert tx.tenants == [key]
    sql, params = tx.connection.calls[0]
    assert sql.startswith("INSERT INTO router_audit")
    assert "created_at" not in sql  # assigned by the database now()
    assert "UPDATE" not in sql and "DELETE" not in sql
    assert params[1] == TENANT  # type: ignore[index]
    with pytest.raises(ValueError, match="tenant"):
        RouterAuditRepository(tx, tenant_id="other-tenant").append(record)
    with pytest.raises(ValueError, match="blank"):
        RouterAuditRepository(tx, tenant_id=" ")


def test_migration_is_append_only_and_has_no_prompt_or_pixel_columns() -> None:
    sql = SQL.read_text(encoding="utf-8")
    assert "OWNER TO migration_role" in sql
    assert "REVOKE ALL ON TABLE tenant_local.router_audit FROM PUBLIC, runtime_role" in sql
    assert "REVOKE UPDATE, DELETE ON TABLE tenant_local.router_audit FROM runtime_role" in sql
    assert "GRANT SELECT, INSERT ON TABLE tenant_local.router_audit TO runtime_role" in sql
    assert "DEFAULT now()" in sql and "DROP TABLE tenant_local.router_audit" in sql
    columns = set(
        re.findall(r"^    ([a-z_]+) (?:uuid|text|jsonb|boolean|smallint|timestamptz)", sql, re.M)
    )
    assert {
        "id",
        "decision_hash",
        "outcome",
        "model_version",
        "parameters",
        "created_at",
    } <= columns
    assert not any(re.search(r"prompt|pixel|image|credential|secret", c) for c in columns)
