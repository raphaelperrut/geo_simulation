"""GEO-1203 composition root: schema validators and the Segmentation-backed mask stage.

Only the composition root may touch several contexts (ADR-081). The Editing use case and the AI
stages never import adapters or each other; they receive these objects through local ports.
"""

import json
from collections.abc import Callable
from functools import cache
from typing import Any, Protocol

from contexts.ai.adapters.capability_registry import PUBLIC
from contexts.ai.adapters.execution_plan import compute_plan_hash, validate_execution_plan_record
from contexts.ai.adapters.prompt_bundle import bundle_format_checker
from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import RoutingRecordPort
from contexts.ai.application.geo_1004_router_audit import RouterAuditService, RouterAuditSink
from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.application.geo_1203_quick_edit import (
    DirectRequestPlanner,
    QuickEditEditStage,
    QuickEditPromptStage,
    SchemaValidators,
)
from contexts.ai.domain.ai_backend import AIBackend
from contexts.editing.application.geo_1203_quick_edit import (
    MAX_VARIATIONS_LIMIT,
    BaseImage,
    LicenseGate,
    MaskResult,
    QuickEditRequest,
    QuickEditService,
    UserMaskInput,
)
from contexts.segmentation.application.geo_0801_segmentation_service import (
    PatchRef,
    SegmentationRequest,
    SegmentationService,
    UserMask,
    UserMaskBackend,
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


class QuickEditInputs(Protocol):
    """Loads the immutable base and the user's mask, scoped by tenant AND project (server-side)."""

    def load(
        self, tenant_id: str, project_id: str, base_id: str, mask_id: str
    ) -> tuple[BaseImage, UserMaskInput] | None: ...


def build_quick_edit_service(
    *,
    license_gate: LicenseGate,
    audit_sink: RouterAuditSink,
    registration_for: Callable[[str], ModelRegistration | None],
    backend_factory: Callable[[int], AIBackend],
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
        max_variations=max_variations,
    )
