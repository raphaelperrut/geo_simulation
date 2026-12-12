"""GEO-1203@1.9 (6a) conformance: direct plan -> mask -> PromptBundle -> router -> Qwen -> audit.

The fake pipeline and the eligible manifest exist ONLY in this test. The published Qwen record
stays EXPERIMENTAL / execution_eligible=false, so the real result is a typed router refusal.
"""

import json
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import Any, BinaryIO
from uuid import UUID

import numpy as np
import pytest
from jsonschema import Draft202012Validator

from apps.api.geo_1203_license_gate import (
    GuardEditLicenseGate,
    LicenseAcceptanceError,
    LicenseHashMismatchError,
    record_owner_license_acceptance,
)
from apps.api.geo_1203_quick_edit_wiring import (
    SegmentationMaskStage,
    build_quick_edit_service,
    schema_validators,
)
from contexts.ai.adapters.capability_registry import PUBLIC
from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import QwenImageEditBackend
from contexts.ai.adapters.model_manifest import validate_model_manifest_record
from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import RoutingRecordPort
from contexts.ai.application.geo_1004_router_audit import RouterAuditRecord, RouterAuditService
from contexts.ai.application.geo_1007_model_manager import (
    Device,
    LocalEnvironment,
    ModelManager,
    ModelRegistration,
)
from contexts.ai.application.geo_1203_quick_edit import (
    DIRECT_MODEL_MANIFEST_ID,
    DIRECT_PLANNER_BACKEND_ID,
    DirectRequestPlanner,
    QuickEditEditStage,
    QuickEditPromptStage,
    UnknownPolicyVersionError,
    UnknownTenantError,
    capability_records,
    registered_capabilities,
    schema_tenant_id,
    snapshot_policy_version,
)
from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    Scope,
    SourceKind,
)
from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.editing.adapters.persistence.geo_1203_quick_edit_sessions import (
    LocalQuickEditSessionStore,
)
from contexts.editing.application.geo_1203_quick_edit import (
    SESSION_APPLIED,
    BaseImage,
    EditRefusedError,
    LicenseDeniedError,
    QuickEditRequest,
    QuickEditService,
    TenantNotAllowedError,
    UserMaskInput,
)
from contexts.segmentation.application.geo_0801_segmentation_service import (
    TenantNotAllowedError as SegmentationTenantNotAllowedError,
)
from contexts.segmentation.application.geo_0801_segmentation_service import (
    user_mask_capability_manifest,
)

pytestmark = pytest.mark.ai_conformance
MODEL_ID = "Qwen-Image-Edit-2511"
WITH_CUDA = LocalEnvironment("12.8", ("synthetic GPU",), "3.10", "9.5")
MANIFEST_FIXTURE = PUBLIC / "examples/valid/model-manifest.json"
NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)
W, H = 4, 3
BASE = bytes((i * 7) % 256 for i in range(3 * W * H))
MASK = bytes(1 if (x in (1, 2) and y == 1) else 0 for y in range(H) for x in range(W))
SCOPE = Scope("local", "org-000001")
GOOGLE = SourcePolicyCatalog.default().resolve("provider-policy.google-satellite")
assert GOOGLE is not None
SOURCE = DataSource(
    scope=SCOPE,
    source_id="src_0123456789",
    owner_principal_id="principal-1",
    kind=SourceKind.WMS,
    location="https://maps.example.test/wms",
    provider_policy_id=GOOGLE.provider_policy_id,
    provider_id=GOOGLE.provider_id,
    spec=GeoSpec(4326, Affine(0.1, 0, 0, 0, -0.1, 1), Bounds(0, 0, 1, 1), NoData(NoDataMode.ALPHA)),
    data_source_id=UUID("01930000-0000-7000-8000-000000002810"),
    license_text_hash="a" * 64,
)


class FakeResult:
    def __init__(self, image: Any) -> None:
        self.images = [image]


class FakePipeline:
    """Test-only stand-in for QwenImageEditPlusPipeline."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def __call__(self, **kwargs: Any) -> FakeResult:
        self.calls.append(kwargs)
        return FakeResult(np.full((H, W, 3), 200, dtype=np.uint8))


class Sink:
    def __init__(self) -> None:
        self.records: list[RouterAuditRecord] = []

    def append(self, record: RouterAuditRecord) -> None:
        self.records.append(record)


class Store:
    """In-memory Sources + Attestations + UsageAudit (the GEO-0403 ports)."""

    def __init__(self, source: DataSource | None = SOURCE) -> None:
        self.source = source
        self.attestations: list[LicenseAttestation] = []
        self.events: list[Any] = []

    def open_by_source_id(self, scope: Scope, source_id: str) -> DataSource | None:
        ok = self.source and self.source.source_id == source_id and scope == self.source.scope
        return self.source if ok else None

    def find(self, *, tenant_id: str, source_id: str) -> list[LicenseAttestation]:
        return list(self.attestations)

    def save(self, item: Any) -> None:
        if isinstance(item, LicenseAttestation):
            self.attestations.append(item)
        else:
            self.events.append(item)


def accept(store: Store, **over: Any) -> LicenseAttestation:
    values: dict[str, Any] = dict(
        scope=SCOPE, principal_id="principal-1", project_id="proj-000001",
        source_id=SOURCE.source_id, accepted_text_hash=SOURCE.license_text_hash,
        at=NOW - timedelta(minutes=1),
    )  # fmt: skip
    values.update(over)
    return record_owner_license_acceptance(store, store, SourcePolicyCatalog.default(), **values)


def gate(store: Store) -> GuardEditLicenseGate:
    return GuardEditLicenseGate(store, store, store, SourcePolicyCatalog.default(), now=lambda: NOW)


def eligible_registry() -> tuple[Any, ...]:
    """TEST-ONLY registry: Qwen promoted to CANARY so the positive path can be proven."""
    return tuple(
        replace(c, production_status="CANARY") if c.backend_id == "ImageEditBackend" else c
        for c in registered_capabilities()
    )


def registration(eligible: bool) -> ModelRegistration:
    return ModelRegistration(
        tenant_id="tenant-local", model_id=MODEL_ID, schema_version="2.0.0", revision="rev-test",
        provider="Qwen", upstream_repository="https://huggingface.co/Qwen/Qwen-Image-Edit-2511",
        runtime_revision="rt", created_at="2026-12-11T00:00:00Z",
        checkpoint_hash=sha256(b"ckpt").hexdigest() if eligible else None,
        execution_eligible=eligible, allow_alternative=False,
    )  # fmt: skip


def backend_factory(root: Path, pipeline: FakePipeline) -> Any:
    folder = root / "tenant-local" / MODEL_ID
    folder.mkdir(parents=True)
    manifest = json.loads(MANIFEST_FIXTURE.read_text(encoding="utf-8"))
    manifest.update(
        model_id=MODEL_ID, revision="rev-test", checkpoint_hash=sha256(b"ckpt").hexdigest(),
        checkpoint_hash_attestation="VERIFIED", capability_maturity="CANARY",
        execution_eligible=True,
    )  # fmt: skip
    manifest["benchmark"].update(status="PROJECT_VERIFIED", promotion_eligible=True)
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "checkpoint").write_bytes(b"ckpt")

    def loader(reg: ModelRegistration, stream: BinaryIO, device: Device, /) -> Any:
        return pipeline

    manager = ModelManager(
        root, "tenant-local", validate_model_manifest_record, loader, lambda: WITH_CUDA
    )

    def make(seed: int) -> QwenImageEditBackend:
        return QwenImageEditBackend(
            manager, model_id=MODEL_ID, to_image=lambda a: a, from_image=lambda a: a
        )

    return make


def build(
    tmp_path: Path, store: Store, *, positive: bool, tenants: tuple[str, ...] | None = None
) -> tuple[QuickEditService, Sink, FakePipeline]:
    validators = schema_validators()
    pipeline, sink = FakePipeline(), Sink()
    registry = eligible_registry() if positive else registered_capabilities()
    records = RoutingRecordPort(compute_decision_hash, decision_from_record, check_stage)
    editor = QuickEditEditStage(
        records=records,
        audit=RouterAuditService(sink, records),
        registration_for=lambda _model: registration(positive),
        backend_factory=backend_factory(tmp_path, pipeline),
        validators=validators,
        registry=registry,
    )
    kwargs: dict[str, Any] = {} if tenants is None else {"allowed_tenants": tenants}
    service = QuickEditService(
        store=LocalQuickEditSessionStore(tmp_path),
        planner=DirectRequestPlanner(validators.planner_result, now=lambda: NOW),
        license_gate=gate(store),
        masks=SegmentationMaskStage(),
        prompts=QuickEditPromptStage(validators, registry, now=lambda: NOW),
        editor=editor,
        **kwargs,
    )
    return service, sink, pipeline


def request(tenant: str = "local", **over: Any) -> QuickEditRequest:
    base = BaseImage(
        "base-000001", tenant, "proj-000001", W, H, BASE, "EPSG:31983", (1.0, 0, 0, 0, -1.0, 0)
    )
    values: dict[str, Any] = dict(
        request_id="req-000001", tenant_id=tenant,
        organization_id="org-000001", project_id="proj-000001",
        principal_id="principal-1", source_id=SOURCE.source_id,
        instruction="pavimentar o quintal", base=base,
        mask=UserMaskInput("mask-000001", tenant, "base-000001", W, H, MASK),
    )  # fmt: skip
    values.update(over)
    return QuickEditRequest(**values)


# -- planner -----------------------------------------------------------------------------------
def test_direct_plan_conforms_to_planner_result_schema() -> None:
    schema = json.loads((PUBLIC / "schemas/planner-result.schema.json").read_text())
    result = DirectRequestPlanner(lambda r: None, now=lambda: NOW).plan(
        "req-000001", " pavimentar "
    )
    Draft202012Validator(schema).validate(result)
    prov = result["provenance"]
    assert prov["planner_backend_id"] == DIRECT_PLANNER_BACKEND_ID == "direct-request-planner-v1"
    assert prov["model_manifest_id"] == DIRECT_MODEL_MANIFEST_ID == "no-model-direct-request"
    assert prov["fallback_used"] is False and prov["fallback_reason"] is None
    assert len(prov["planner_backend_id"]) >= 8 and len(prov["model_manifest_id"]) >= 8
    assert result == DirectRequestPlanner(lambda r: None, now=lambda: NOW).plan(
        "req-000001", "pavimentar"
    )
    registry_ids = {c.model_manifest_id for c in registered_capabilities()}
    assert DIRECT_MODEL_MANIFEST_ID not in registry_ids
    assert DIRECT_PLANNER_BACKEND_ID not in {c.backend_id for c in registered_capabilities()}


# -- registry ----------------------------------------------------------------------------------
def test_registry_records_are_schema_valid_and_real() -> None:
    schema = json.loads((PUBLIC / "schemas/capability-registry.schema.json").read_text())
    records = {r["capability_manifest_id"]: r for r in capability_records()}
    for record in records.values():
        Draft202012Validator(schema).validate(record)
    mask = records["segmentation-user-mask-v1"]
    assert mask["backend_id"] == "SegmentationBackend"
    assert mask["model_manifest_id"] == "no-model-user-mask"
    assert mask["production_status"] == "EXPERIMENTAL" and mask["tenant_allowlist"] == []
    assert mask == {**user_mask_capability_manifest(), "maximum_pixels": mask["maximum_pixels"]}  # noqa: E501
    edit = records["image-edit-qwen-image-edit-2511-v1"]
    assert edit["supported_operations"] == ["image.edit.v1"]
    assert edit["tenant_allowlist"] and "sam" not in str(records).lower()
    assert "kimi" not in str(records).lower()


# -- real result: typed refusal ---------------------------------------------------------------
def test_real_manifest_is_ineligible_so_result_is_a_typed_refusal(tmp_path: Path) -> None:
    store = Store()
    accept(store)
    service, sink, pipeline = build(tmp_path, store, positive=False)
    with pytest.raises(EditRefusedError) as raised:
        service.submit(request())
    assert raised.value.reason_codes and raised.value.audit_id
    assert pipeline.calls == []  # no silent fallback, no execution
    assert [r.outcome for r in sink.records] == ["REFUSED"]
    assert not hasattr(raised.value, "plan")  # refusal: no ExecutionPlan is emitted


def test_production_composition_refuses_with_the_real_registry(tmp_path: Path) -> None:
    store = Store()
    accept(store)
    sink = Sink()

    def no_backend(seed: int) -> Any:
        raise AssertionError("the backend must not be built when the router refuses")

    service = build_quick_edit_service(
        license_gate=gate(store),
        audit_sink=sink,
        registration_for=lambda _model: registration(False),
        backend_factory=no_backend,
        store=LocalQuickEditSessionStore(tmp_path),
    )
    with pytest.raises(EditRefusedError):
        service.submit(request())
    assert [r.outcome for r in sink.records] == ["REFUSED"]


def test_plan_is_materialized_after_admission_with_real_references(tmp_path: Path) -> None:
    store = Store()
    accept(store)
    service, sink, pipeline = build(tmp_path, store, positive=True)
    req = request()
    validators = schema_validators()
    planner_result = DirectRequestPlanner(validators.planner_result, now=lambda: NOW).plan(
        req.request_id, req.instruction
    )
    mask = SegmentationMaskStage().materialize(req)
    decision = gate(store).authorize(req)
    compiled = service._prompts.compile(req, planner_result, mask, decision, 7, 0)
    result = service._editor.edit(req, mask, compiled, decision, 7, planner_result)
    plan = result.plan
    routing_id = plan["plan"]["routing_decisions"][0]
    assert re.fullmatch(r"edit-[0-9a-f]{32}", routing_id)  # real router decision id
    assert plan["plan"]["provider_policy_snapshot_ids"] == [
        p["policy_snapshot_id"] for p in compiled.bundle["policy_snapshots"]
    ]
    edit_op = next(o for o in plan["operations"] if o["capability_id"] == "image.edit.v1")
    assert edit_op["routing_decision_id"] == routing_id
    assert edit_op["prompt_bundle_id"] == compiled.bundle["prompt_bundle_id"]
    assert len(sink.records) == 1 and len(pipeline.calls) == 1  # routed once, then executed
    ops = [n["operation_id"] for n in plan["plan"]["operations_dag"]]
    assert ops == ["op_plan_0001", "op_mask_0001", "op_compile_0001", "op_edit_0001"]


# -- positive chain (test-only fake + eligible manifest) ---------------------------------------
@pytest.mark.parametrize("tenant", ["local", "dev-local"])
def test_full_chain_with_provenance_and_audit(tmp_path: Path, tenant: str) -> None:
    store = Store(replace(SOURCE, scope=Scope(tenant, "org-000001")))
    accept(store, scope=Scope(tenant, "org-000001"))
    service, sink, pipeline = build(tmp_path, store, positive=True)
    req = request(tenant, source_id=SOURCE.source_id, variations=2)
    session = service.submit(req)
    assert len(pipeline.calls) == 2 and [r.outcome for r in sink.records] == ["ROUTED"] * 2
    first, second = (v.lineage for v in session.variations)
    assert first.seed != second.seed and first.lineage_id != second.lineage_id
    assert first.backend_id and first.model_version == "Qwen-Image-Edit-2511@rev-test"
    assert re.fullmatch(r"[0-9a-f]{64}", first.prompt_bundle_hash)
    assert first.prompt_bundle_hash != second.prompt_bundle_hash  # content incl. seed
    assert first.license_policy_version == "v2" and first.attestation_id  # original in lineage
    assert str(sink.records[0].id) == first.audit_id
    assert first.plan_hash and first.plan_hash != second.plan_hash
    # Kimi / SAM absent, mask from the UserMaskBackend.
    assert first.mask_input_hash and "sam" not in str(first).lower()
    applied = service.choose(session.session_id, tenant, req.principal_id, 0)
    assert applied.state == SESSION_APPLIED and applied.base.data == BASE
    out = np.frombuffer(
        service.effective_image(session.session_id, tenant, req.principal_id), dtype=np.uint8
    )
    base = np.frombuffer(BASE, dtype=np.uint8)
    keep = np.repeat(np.frombuffer(MASK, dtype=np.uint8) == 0, 3)
    assert np.array_equal(out[keep], base[keep]) and (out[~keep] == 200).all()
    service.rollback(session.session_id, tenant, req.principal_id)
    assert service.effective_image(session.session_id, tenant, req.principal_id) == BASE


def test_plan_and_bundle_follow_adr_031_and_snapshot_version(tmp_path: Path) -> None:
    store = Store()
    accept(store)
    validators = schema_validators()
    stage = QuickEditPromptStage(validators, eligible_registry(), now=lambda: NOW)
    planner = DirectRequestPlanner(validators.planner_result, now=lambda: NOW)
    req = request()
    mask = SegmentationMaskStage().materialize(req)
    decision = gate(store).authorize(req)
    compiled = stage.compile(req, planner.plan("req-000001", req.instruction), mask, decision, 7, 0)
    text = json.dumps(compiled.bundle)
    assert '"policy_version": "2.0.0"' in text  # snapshot form, only inside the bundle
    assert '"original_policy_version": "v2"' in text  # original kept as the lineage reference
    assert not hasattr(compiled, "plan")  # no ExecutionPlan before the router admitted the edit


# -- tenant ------------------------------------------------------------------------------------
def test_other_tenant_is_denied(tmp_path: Path) -> None:
    service, _, _ = build(tmp_path, Store(), positive=True)
    with pytest.raises(TenantNotAllowedError):
        service.submit(request("tenant-other"))
    with pytest.raises(UnknownTenantError):
        schema_tenant_id("tenant-other")
    # Defence in depth: the mask stage (SegmentationService) enforces ALLOWED_TENANTS itself.
    with pytest.raises(SegmentationTenantNotAllowedError):
        SegmentationMaskStage().materialize(request("tenant-other"))


# -- license gate (ADR-062) --------------------------------------------------------------------
def test_without_attestation_edit_is_denied(tmp_path: Path) -> None:
    service, sink, pipeline = build(tmp_path, Store(), positive=True)
    with pytest.raises(LicenseDeniedError):
        service.submit(request())
    assert pipeline.calls == [] and sink.records == []


def test_valid_v2_attestation_passes_and_snapshot_is_2_0_0() -> None:
    store = Store()
    attestation = accept(store)
    assert attestation.policy_version == "v2"
    decision = gate(store).authorize(request())
    assert decision.allowed and decision.policy_version == "v2"
    assert decision.attestation_id == str(attestation.attestation_id)
    assert snapshot_policy_version("v2") == "2.0.0"


@pytest.mark.parametrize("version", ["2.0.0", "v1", "V2", "", "v3"])
def test_snapshot_mapping_is_explicit_and_unidirectional(version: str) -> None:
    with pytest.raises(UnknownPolicyVersionError):
        snapshot_policy_version(version)


@pytest.mark.parametrize("version", ["2.0.0", "v1"])
def test_attestation_with_other_version_is_denied(version: str) -> None:
    store = Store()
    store.attestations.append(replace(accept(Store()), policy_version=version))
    assert not gate(store).authorize(request()).allowed


def test_only_the_owner_can_accept_the_license() -> None:
    with pytest.raises(LicenseAcceptanceError):
        accept(Store(), principal_id="intruder")
    with pytest.raises(LicenseAcceptanceError):
        accept(Store(None))


def test_acceptance_binds_the_hash_the_owner_saw() -> None:
    store = Store()
    with pytest.raises(ValueError, match="invalid license text hash"):
        accept(store, accepted_text_hash="A" * 64)
    with pytest.raises(LicenseHashMismatchError):
        accept(store, accepted_text_hash="b" * 64)
    assert store.attestations == []
    accepted = accept(store, accepted_text_hash="a" * 64)
    assert accepted.text_hash == "a" * 64
