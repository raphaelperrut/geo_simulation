"""GEO-1203 composition root: schema validators and the Segmentation-backed mask stage.

Only the composition root may touch several contexts (ADR-081). The Editing use case and the AI
stages never import adapters or each other; they receive these objects through local ports.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import cache
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import UUID

import rasterio  # type: ignore[import-untyped]
from rasterio.errors import RasterioError  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]
from starlette.datastructures import State

from apps.api.geo_1203_license_gate import GuardEditLicenseGate, record_owner_license_acceptance
from contexts.ai.adapters.capability_registry import PUBLIC
from contexts.ai.adapters.execution_plan import compute_plan_hash, validate_execution_plan_record
from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import (
    QwenImageEditBackend,
    QwenImageEditLoader,
    QwenMemoryConfig,
)
from contexts.ai.adapters.model_manifest import validate_model_manifest_record
from contexts.ai.adapters.persistence.geo_1004_router_audit import RouterAuditRepository
from contexts.ai.adapters.prompt_bundle import bundle_format_checker
from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import RoutingRecordPort
from contexts.ai.application.geo_1004_router_audit import (
    RouterAuditRecord,
    RouterAuditService,
    RouterAuditSink,
)
from contexts.ai.application.geo_1007_model_manager import ModelManager, ModelRegistration
from contexts.ai.application.geo_1203_quick_edit import (
    QWEN_MODEL_MANIFEST_ID,
    DirectRequestPlanner,
    QuickEditEditStage,
    QuickEditPromptStage,
    SchemaValidators,
    schema_tenant_id,
)
from contexts.ai.domain.ai_backend import AIBackend
from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.adapters.persistence.geo_0404_audit_log_de_fonte_externa import (
    SourceUsageAuditRepository,
)
from contexts.catalog.adapters.persistence.license_attestation_repository import (
    LicenseAttestationRepository,
)
from contexts.catalog.adapters.persistence.source_terms_repository import SourceTermsRepository
from contexts.catalog.domain.data_source import Scope
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.editing.adapters.persistence.geo_1203_quick_edit_sessions import (
    LocalQuickEditSessionStore,
)
from contexts.editing.application.geo_1203_quick_edit import (
    ALLOWED_TENANTS,
    MAX_VARIATIONS_LIMIT,
    BaseImage,
    InvalidQuickEditRequestError,
    LicenseDecision,
    LicenseGate,
    MaskResult,
    QuickEditInputs,
    QuickEditRequest,
    QuickEditService,
    SessionStore,
    UserMaskInput,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import MAX_MASK_SIDE
from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.segmentation.application.geo_0801_segmentation_service import (
    PatchRef,
    SegmentationRequest,
    SegmentationService,
    UserMask,
    UserMaskBackend,
)
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0901_expiracao_de_artefatos import (
    is_expired,
    parse_retention_days,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord
from contexts.storage.application.ports import ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)
from workers.pipeline.geo_0901_config_previa import _root

_ARTIFACT_LIMIT = 4 * (MAX_MASK_SIDE + 1) ** 2
_QWEN_PUBLICATION = (
    Path(__file__).resolve().parents[2] / "10-audit/evidence/GEO-1202/1.9/model-manifest.json"
)


@cache
def _schema(name: str) -> dict[str, Any]:
    schema: dict[str, Any] = json.loads((PUBLIC / "schemas" / name).read_text(encoding="utf-8"))
    return schema


def _validate_planner_result(record: dict[str, Any]) -> None:
    from jsonschema import Draft202012Validator

    Draft202012Validator(
        _schema("planner-result.schema.json"), format_checker=bundle_format_checker()
    ).validate(record)


def _validate_prompt_bundle(record: dict[str, Any]) -> None:
    from jsonschema import Draft202012Validator

    Draft202012Validator(
        _schema("prompt-bundle.schema.json"), format_checker=bundle_format_checker()
    ).validate(record)


def schema_validators() -> SchemaValidators:
    return SchemaValidators(
        planner_result=_validate_planner_result,
        prompt_bundle=_validate_prompt_bundle,
        execution_plan=validate_execution_plan_record,
        hash_plan=compute_plan_hash,
    )


class SegmentationMaskStage:
    """Editing ``MaskStage`` over SegmentationService/UserMaskBackend (GEO-0801@1.9)."""

    def __init__(self, service: SegmentationService | None = None) -> None:
        self._service = service or SegmentationService([UserMaskBackend()])

    def materialize(self, request: QuickEditRequest) -> MaskResult:
        base, mask = request.base, request.mask
        artifact = self._service.segment(  # enforces ALLOWED_TENANTS and mask/patch checks
            SegmentationRequest(
                request.tenant_id,
                PatchRef(base.crs, base.transform, base.width, base.height),
                UserMask(mask.width, mask.height, mask.data),
            )
        )
        lineage = artifact.lineage
        return MaskResult(
            artifact.width,
            artifact.height,
            artifact.data,
            lineage.input_hash,
            lineage.backend_id,
            lineage.capability_manifest_id,
            lineage.model_manifest_id,
            lineage.model_version,
        )


class ArtifactQuickEditInputs:
    """Load the RGB patch and its matching mask from a completed preview (GEO-0903)."""

    def __init__(
        self,
        artifacts: JobArtifactRepository,
        jobs: ProcessingJobRepository,
        reader: LocalDiskObjectStore,
        retention_days: int,
    ) -> None:
        self._artifacts, self._jobs, self._reader = artifacts, jobs, reader
        self._retention_days = retention_days

    def _read(self, record: JobArtifactRecord) -> bytes:
        data = self._reader.read_object(record.tenant_id, record.storage_uri, _ARTIFACT_LIMIT)
        if len(data) != record.size_bytes or sha256(data).hexdigest() != record.sha256:
            raise InvalidQuickEditRequestError("artifact integrity check failed")
        return data

    def load(
        self, tenant_id: str, project_id: str, source_id: str, base_id: str, mask_id: str
    ) -> tuple[BaseImage, UserMaskInput] | None:
        try:
            project, base_uuid, mask_uuid = UUID(project_id), UUID(base_id), UUID(mask_id)
        except ValueError:
            return None
        tenant = derive_uuid7("tenant", tenant_id)
        records = {
            row.artifact_id: row
            for row in self._artifacts.find_project_artifacts(
                tenant, project, (base_uuid, mask_uuid)
            )
        }
        base, mask = records.get(base_uuid), records.get(mask_uuid)
        if (
            base is None
            or mask is None
            or base.job_id != mask.job_id
            or (base.role, base.media_type) != ("patch", "image/tiff")
            or (mask.role, mask.media_type) != ("mask", "image/png")
        ):
            return None
        now = datetime.now(UTC)
        if any(is_expired(record.created_at, now, self._retention_days) for record in (base, mask)):
            return None
        producer = self._jobs.get(tenant, base.job_id)
        if (
            producer is None
            or producer.state != "SUCCEEDED"
            or producer.job_type != "prepare_preview"
            or producer.job.project_id not in (project, derive_uuid7("project", project_id))
            or producer.payload.get("source_id") != source_id
        ):
            return None
        try:
            base_data, mask_data = self._read(base), self._read(mask)
        except ObjectStoreError:
            return None
        return _decode_inputs(
            tenant_id, project_id, str(base_uuid), str(mask_uuid), base_data, mask_data
        )


def _decode_inputs(
    tenant_id: str, project_id: str, base_id: str, mask_id: str, base: bytes, mask: bytes
) -> tuple[BaseImage, UserMaskInput]:
    try:
        with (
            rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_PAM_ENABLED="NO"),
            MemoryFile(base, ext=".tif") as patch_file,
            MemoryFile(mask, ext=".png") as mask_file,
            patch_file.open(driver="GTiff") as patch,
            mask_file.open(driver="PNG") as selection,
        ):
            width, height = patch.width, patch.height
            if (
                patch.driver != "GTiff"
                or selection.driver != "PNG"
                or patch.crs is None
                or patch.nodata is not None
                or patch.count != 3
                or set(patch.dtypes) != {"uint8"}
                or not (1 <= width <= MAX_MASK_SIDE and 1 <= height <= MAX_MASK_SIDE)
                or (selection.width, selection.height) != (width, height)
                or selection.count != 1
                or selection.dtypes != ("uint8",)
            ):
                raise InvalidQuickEditRequestError("unsupported patch or mask grid")
            pixels = patch.read().transpose(1, 2, 0)
            selected = selection.read(1)
            if not ((selected == 0) | (selected == 1) | (selected == 255)).all():
                raise InvalidQuickEditRequestError("mask is not binary")
            t = patch.transform
            return (
                BaseImage(
                    base_id,
                    tenant_id,
                    project_id,
                    width,
                    height,
                    pixels.tobytes(),
                    patch.crs.to_string(),
                    (t.a, t.b, t.c, t.d, t.e, t.f),
                ),
                UserMaskInput(
                    mask_id, tenant_id, base_id, width, height, (selected != 0).tobytes()
                ),
            )
    except RasterioError:
        raise InvalidQuickEditRequestError("unreadable patch or mask") from None


class CatalogQuickEditLicense:
    """Open the Catalog UoW for each authorization or owner acceptance."""

    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow
        self._catalog = SourcePolicyCatalog.default()

    def authorize(self, request: QuickEditRequest) -> LicenseDecision:
        with self._uow.begin(request.tenant_id) as connection:
            gate = GuardEditLicenseGate(
                DataSourceRepository(connection),
                LicenseAttestationRepository(connection),
                SourceUsageAuditRepository(connection, tenant_id=request.tenant_id),
                self._catalog,
            )
            return gate.authorize(request)

    def terms(self, tenant: str, organization: str, source_id: str) -> tuple[str, str] | None:
        """Read-only: (text, hash) of the source terms, scoped by tenant; None if unavailable."""
        with self._uow.begin(tenant) as connection:
            source = DataSourceRepository(connection).open_by_source_id(
                Scope(tenant, organization), source_id
            )
            policy = None if source is None else self._catalog.resolve(source.provider_policy_id)
            if source is None or policy is None or source.license_text_hash is None:
                return None
            found = SourceTermsRepository(connection, tenant_id=tenant).get(
                f"{policy.provider_policy_id}.terms", 1
            )
            if found is None or found.license_text_hash != source.license_text_hash:
                return None
            return found.text, found.license_text_hash

    def accept(
        self,
        tenant: str,
        organization: str,
        principal: str,
        project: str,
        source_id: str,
        accepted_text_hash: str,
    ) -> UUID:
        with self._uow.begin(tenant) as connection:
            return record_owner_license_acceptance(
                DataSourceRepository(connection),
                LicenseAttestationRepository(connection),
                self._catalog,
                scope=Scope(tenant, organization),
                principal_id=principal,
                project_id=project,
                source_id=source_id,
                accepted_text_hash=accepted_text_hash,
                at=datetime.now(UTC),
            ).attestation_id


class _ScopedRouterAudit:
    def __init__(self, transactions: TransactionManager) -> None:
        self._repositories = {
            schema_tenant_id(tenant): RouterAuditRepository(
                transactions, tenant_id=schema_tenant_id(tenant), connection_tenant=tenant
            )
            for tenant in ALLOWED_TENANTS
        }

    def append(self, record: RouterAuditRecord) -> None:
        self._repositories[record.tenant_id].append(record)


@dataclass(frozen=True)
class QuickEditRuntime:
    service: QuickEditService
    inputs: QuickEditInputs
    license: CatalogQuickEditLicense


def build_quick_edit_runtime(environ: Mapping[str, str]) -> QuickEditRuntime | None:
    root = environ.get("GEO_JOB_ARTIFACT_ROOT")
    if not root:
        return None
    artifact_root = _root(root)
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    license_gate = CatalogQuickEditLicense(UnitOfWork(transactions))
    inputs = ArtifactQuickEditInputs(
        JobArtifactRepository(transactions),
        ProcessingJobRepository(transactions),
        LocalDiskObjectStore(artifact_root, StorageLimits(default_max_bytes=_ARTIFACT_LIMIT)),
        parse_retention_days(environ.get("GEO_JOB_ARTIFACT_RETENTION_DAYS")),
    )
    publication = json.loads(_QWEN_PUBLICATION.read_text(encoding="utf-8"))
    manifest = publication["public_manifest"]

    def registration_for(model_id: str) -> ModelRegistration | None:
        if model_id != QWEN_MODEL_MANIFEST_ID:
            return None
        # The published projection has no revision/checkpoint pins yet. Preserve that refusal.
        return ModelRegistration(
            "",
            model_id,
            manifest["schema_version"],
            manifest["revision"] or "",
            manifest["provider"],
            manifest["upstream_repository"],
            manifest["runtime_engine"]["revision"] or "",
            publication["recorded_at_utc"],
            manifest["checkpoint_hash"],
            False,
            False,
        )

    def backend_factory(seed: int) -> AIBackend:
        # The router must admit the publication before it can reach this factory.
        config = replace(QwenMemoryConfig.from_env(environ), seed=seed)
        manager = ModelManager(
            artifact_root, "local", validate_model_manifest_record, QwenImageEditLoader(config)
        )
        return QwenImageEditBackend(manager, config=config)

    return QuickEditRuntime(
        build_quick_edit_service(
            license_gate=license_gate,
            audit_sink=_ScopedRouterAudit(transactions),
            registration_for=registration_for,
            backend_factory=backend_factory,
            store=LocalQuickEditSessionStore(artifact_root),
        ),
        inputs,
        license_gate,
    )


@dataclass
class QuickEditState:
    quick_edit_service: QuickEditService | None = None
    quick_edit_inputs: QuickEditInputs | None = None
    quick_edit_license: CatalogQuickEditLicense | None = None


def configure_quick_edit(state: QuickEditState | State, environ: Mapping[str, str]) -> None:
    runtime = build_quick_edit_runtime(environ)
    state.quick_edit_service = runtime.service if runtime else None
    state.quick_edit_inputs = runtime.inputs if runtime else None
    state.quick_edit_license = runtime.license if runtime else None


def build_quick_edit_service(
    *,
    license_gate: LicenseGate,
    audit_sink: RouterAuditSink,
    registration_for: Callable[[str], ModelRegistration | None],
    backend_factory: Callable[[int], AIBackend],
    store: SessionStore,
    max_variations: int = MAX_VARIATIONS_LIMIT,
) -> QuickEditService:
    """Production composition: real registry, real EditRouter and RouterAudit.

    No fallback and no mock here: with the published Qwen manifest ``execution_eligible=false``
    the router refuses and the use case raises ``EditRefusedError``.
    """
    validators = schema_validators()
    records = RoutingRecordPort(compute_decision_hash, decision_from_record, check_stage)
    return QuickEditService(
        planner=DirectRequestPlanner(validators.planner_result),
        license_gate=license_gate,
        masks=SegmentationMaskStage(),
        prompts=QuickEditPromptStage(validators),
        editor=QuickEditEditStage(
            records=records,
            audit=RouterAuditService(audit_sink, records),
            registration_for=registration_for,
            backend_factory=backend_factory,
            validators=validators,
        ),
        store=store,
        max_variations=max_variations,
    )
