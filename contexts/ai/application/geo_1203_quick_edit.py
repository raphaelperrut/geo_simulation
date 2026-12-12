"""GEO-1203@1.9 Quick Edit, AI side: direct plan, registry, PromptBundle, router, backend.

Implements, by structural typing, the stage ports that Editing declares locally (Editing never
imports this module and this module never imports Editing, adapters or another context).
Schema validation and the routing-record functions arrive as injected callables.

- ``direct_planner_result``: deterministic "direct plan" (no model, no network). It produces a
  PlannerResult.v1 with the reserved "no model" ids, assigned here on the server. These ids live
  outside the Capability Registry and outside the router; they never replace the router, the
  license gate (guard_edit/attestation) nor the mask/edit capability checks.
- ``registered_capabilities``: real registry records for ``mask.segment.v1`` (UserMaskBackend,
  EXPERIMENTAL) and ``image.edit.v1`` (Qwen, EXPERIMENTAL).
- ``snapshot_policy_version``: one explicit, unidirectional table used ONLY for the PromptBundle
  policy snapshot ("v2" -> "2.0.0"). The original "v2" stays the only reference in the
  attestation validation and in the lineage.
- Kimi and SAM are absent. A router refusal is returned as ``EditRefusal`` (typed), never
  converted into success; the production manifest of Qwen stays ``execution_eligible=false``.
"""

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any

import numpy as np

from contexts.ai.application.geo_1001_implementar_editrouter import (
    EditCandidate,
    EditRoutingRequest,
    RoutedEdit,
    RoutingRecordPort,
    route,
)
from contexts.ai.application.geo_1004_router_audit import RouterAuditService
from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.domain.ai_backend import AIBackend, BackendRequest
from contexts.ai.domain.capability_registry import (
    Capability,
    CapabilityQuery,
    exclusion_reasons,
)
from contexts.ai.domain.routing import EDITOR_PRECONDITIONS, FallbackLimit

DIRECT_PLANNER_BACKEND_ID = "direct-request-planner-v1"
DIRECT_MODEL_MANIFEST_ID = "no-model-direct-request"
USER_MASK_MODEL_MANIFEST_ID = "no-model-user-mask"
RESERVED_NO_MODEL_IDS = frozenset(
    {DIRECT_PLANNER_BACKEND_ID, DIRECT_MODEL_MANIFEST_ID, USER_MASK_MODEL_MANIFEST_ID}
)
QWEN_MODEL_MANIFEST_ID = "Qwen-Image-Edit-2511"
MASK_CAPABILITY_ID = "segmentation-user-mask-v1"
EDIT_CAPABILITY_ID = "image-edit-qwen-image-edit-2511-v1"
QUALITY_PROFILE = "geo-edit-standard-v1"
DEFAULT_VRAM_BUDGET_MB = 24576
PUBLISHED_AT = "2026-12-11T00:00:00Z"

# Tenant ids as they must appear in schema-bound records (PromptBundle/routing need >= 8 chars).
# Explicit table: an unknown tenant is refused, never derived.
SCHEMA_TENANT_IDS = MappingProxyType({"local": "tenant-local", "dev-local": "dev-local"})

# Policy snapshot versions (PromptBundle schema needs semver). Explicit and unidirectional.
POLICY_SNAPSHOT_VERSIONS = MappingProxyType({"v2": "2.0.0"})


class QuickEditAIError(ValueError):
    """Typed AI-side error."""


class UnknownPolicyVersionError(QuickEditAIError):
    """The policy version has no entry in the snapshot table (refused)."""


class UnknownTenantError(QuickEditAIError):
    """The tenant has no schema-bound id."""


class MaskCapabilityNotRegisteredError(QuickEditAIError):
    """The mask backend/model is not published in the Capability Registry for this tenant."""


def snapshot_policy_version(policy_version: str) -> str:
    """Map the original ProviderPolicy version to its PromptBundle snapshot version."""
    try:
        return POLICY_SNAPSHOT_VERSIONS[policy_version]
    except (KeyError, TypeError):
        raise UnknownPolicyVersionError("policy version has no snapshot mapping") from None


def schema_tenant_id(tenant_id: str) -> str:
    try:
        return SCHEMA_TENANT_IDS[tenant_id]
    except (KeyError, TypeError):
        raise UnknownTenantError("tenant has no schema-bound id") from None


def canonical_json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _iso(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# -- registry ---------------------------------------------------------------------------------
def capability_records() -> tuple[dict[str, Any], ...]:
    """Published records (capability-registry schema) for mask.segment.v1 and image.edit.v1.

    mask.segment.v1: ``tenant_allowlist`` is EMPTY on purpose (owner decision). The record has no
    model and no network; tenant isolation comes from the SegmentationService ALLOWED_TENANTS
    (local, dev-local) and from the server-side authorization (guard_edit + attestation). The
    registry schema needs >= 8 chars per tenant, so "local" is not publishable.
    image.edit.v1 (Qwen) is restricted to the schema-bound ids of the same two tenants.
    """
    return (
        {
            "schema_version": "1.1.0",
            "capability_manifest_id": MASK_CAPABILITY_ID,
            "backend_id": "SegmentationBackend",
            "model_manifest_id": USER_MASK_MODEL_MANIFEST_ID,
            "supported_operations": ["mask.segment.v1"],
            "supported_modalities": ["RASTER", "MASK"],
            "supports_mask": True,
            "supports_scribble": False,
            "supports_reference_images": False,
            "maximum_pixels": 4096 * 4096,
            "required_vram_mb": 0,
            "supported_dtypes": ["runtime-defined"],
            "license_status": "APPROVED",
            "production_status": "EXPERIMENTAL",
            "quality_profile": "user-mask-passthrough-v1",
            "timeout_profile": "local-deterministic",
            "tenant_allowlist": [],
            "published_at": PUBLISHED_AT,
        },
        {
            "schema_version": "1.1.0",
            "capability_manifest_id": EDIT_CAPABILITY_ID,
            "backend_id": "ImageEditBackend",
            "model_manifest_id": QWEN_MODEL_MANIFEST_ID,
            "supported_operations": ["image.edit.v1"],
            "supported_modalities": ["TEXT", "MASK", "RASTER"],
            "supports_mask": True,
            "supports_scribble": False,
            "supports_reference_images": False,
            "maximum_pixels": 4096 * 4096,
            "required_vram_mb": 16384,
            "supported_dtypes": ["bf16", "fp8"],
            "license_status": "APPROVED",
            "production_status": "EXPERIMENTAL",
            "quality_profile": QUALITY_PROFILE,
            "timeout_profile": "default",
            "tenant_allowlist": sorted(set(SCHEMA_TENANT_IDS.values())),
            "published_at": PUBLISHED_AT,
        },
    )


def capability_from_record(record: Mapping[str, Any]) -> Capability:
    return Capability(
        capability_manifest_id=record["capability_manifest_id"],
        backend_id=record["backend_id"],
        model_manifest_id=record["model_manifest_id"],
        supported_operations=tuple(record["supported_operations"]),
        supported_modalities=tuple(record["supported_modalities"]),
        supports_mask=record["supports_mask"],
        supports_scribble=record["supports_scribble"],
        supports_reference_images=record["supports_reference_images"],
        maximum_pixels=record["maximum_pixels"],
        required_vram_mb=record["required_vram_mb"],
        supported_dtypes=tuple(record["supported_dtypes"]),
        license_status=record["license_status"],
        production_status=record["production_status"],
        quality_profile=record["quality_profile"],
        timeout_profile=record["timeout_profile"],
        published_at=record["published_at"],
        tenant_allowlist=tuple(record["tenant_allowlist"]),
    )


def registered_capabilities() -> tuple[Capability, ...]:
    return tuple(capability_from_record(r) for r in capability_records())


# -- direct planner ---------------------------------------------------------------------------
class DirectRequestPlanner:
    """PlannerStage: deterministic, no model, no fallback; ids are server-assigned."""

    def __init__(
        self,
        validate: Callable[[dict[str, Any]], None],
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._validate, self._now = validate, now

    def plan(self, request_id: str, instruction: str) -> dict[str, Any]:
        text = instruction.strip()
        result: dict[str, Any] = {
            "schema_version": "1.0.0",
            "planner_result_id": "planres_" + sha256_hex(f"{request_id}|{text}")[:24],
            "status": "READY",
            "intent": {
                "operation": "edit",
                "targets": ["user-drawn mask"],
                "preserve": ["everything outside the mask"],
                "constraints": ["edit only inside the supplied mask"],
            },
            "mask_plan": {
                "semantic_targets": ["user-drawn mask"],
                "positive_hints": [],
                "negative_hints": [],
                "spatial_hints": ["use the mask already drawn by the user"],
                "confidence": 1.0,
            },
            "prompt_plan": {
                "instruction": text,
                "positive_directives": [],
                "negative_directives": ["do not change anything outside the mask"],
                "references": [],
            },
            "execution_preferences": {"quality_profile": QUALITY_PROFILE},
            "warnings": [],
            "provenance": {
                "request_id": f"req_{request_id}",
                "planner_backend_id": DIRECT_PLANNER_BACKEND_ID,
                "model_manifest_id": DIRECT_MODEL_MANIFEST_ID,
                "generated_at": _iso(self._now()),
                "fallback_used": False,
                "fallback_reason": None,
            },
        }
        self._validate(result)
        return result


# -- prompt bundle and execution plan ----------------------------------------------------------
def bundle_payload_hash(bundle: Mapping[str, Any]) -> str:
    """SHA-256 of the canonical content (sorted keys) without ``integrity.payload_hash``."""
    body = json.loads(canonical_json(bundle))
    body["integrity"].pop("payload_hash", None)
    return sha256_hex(canonical_json(body))


def compile_prompt_bundle(
    *,
    tenant_id: str,
    organization_id: str,
    project_id: str,
    principal_id: str,
    request_id: str,
    correlation_id: str,
    instruction: str,
    base_id: str,
    base_sha256: str,
    mask_sha256: str,
    seed: int,
    policy_version: str,
    attestation_id: str | None,
    created_at: datetime,
) -> dict[str, Any]:
    """Deterministic compilation of the PromptBundle v2 (no template service, no model)."""
    snapshot_version = snapshot_policy_version(policy_version)
    conditions = {"attestation_id": attestation_id, "original_policy_version": policy_version}
    template_hash = sha256_hex("quick-edit-direct-template-1.0.0")
    bundle: dict[str, Any] = {
        "schema_version": "2.0.0",
        "kind": "PROMPT_BUNDLE",
        "prompt_bundle_id": "pb_" + sha256_hex(f"{request_id}|{seed}")[:24],
        "revision": 1,
        "tenant_id": schema_tenant_id(tenant_id),
        "organization_id": organization_id,
        "project_id": project_id,
        "template_ref": {
            "template_id": "tpl_quick_edit_direct_001",
            "template_version": "1.0.0",
            "template_hash": template_hash,
            "edit_case_id": "edit_case_quick_edit_001",
            "edit_case_version": "1.0.0",
            "compiler_profile": "direct-request-v1",
            "catalog_snapshot_id": "catalog_snapshot_quick_edit_001",
        },
        "prompts": {
            "locale": "pt-BR",
            "user_prompt": instruction,
            "internal_prompt": (
                f"{instruction} Edit only inside the supplied mask and preserve all surroundings."
            ),
            "negative_prompt": "changes outside the mask, text, watermark",
            "compiled_fragments": [],
        },
        "slots": [
            {
                "name": "seed",
                "slot_type": "SEED",
                "required": True,
                "source": "SYSTEM",
                "value": seed,
                "normalized_value": seed,
                "constraints": {"minimum": 0},
                "sensitive": False,
                "include_in_hash": True,
                "validation_status": "VALID",
            }
        ],
        "inputs": [
            {
                "artifact_id": base_id,
                "role": "SOURCE_RASTER",
                "artifact_type": "COG",
                "sha256": base_sha256,
                "binding": "source_image",
                "required": True,
                "expected_media_types": [
                    "image/tiff; application=geotiff; profile=cloud-optimized"
                ],
                "grid_relation": "PRIMARY",
            },
            {
                "artifact_id": "mask_" + mask_sha256[:24],
                "role": "MASK",
                "artifact_type": "MASK",
                "sha256": mask_sha256,
                "binding": "edit_mask",
                "required": True,
                "expected_media_types": ["image/tiff; application=geotiff"],
                "grid_relation": "SAME_GRID",
            },
        ],
        "policy_snapshots": [
            {
                "policy_snapshot_id": "policy_snapshot_license_"
                + sha256_hex(canonical_json(conditions))[:16],
                "policy_type": "LICENSE",
                "policy_version": snapshot_version,
                "decision": "ALLOW_WITH_CONDITIONS",
                "conditions": conditions,
                "content_hash": sha256_hex(canonical_json(conditions)),
                "evaluated_at": _iso(created_at),
                "evaluator": "guard-edit-server",
            }
        ],
        "routing_hints": {
            "required_capabilities": ["image.edit.v1"],
            "preferred_backend_ids": ["ImageEditBackend"],
            "forbidden_backend_ids": [],
            "execution_modes": ["LOCAL_SERVICE"],
            "minimum_quality_profile": QUALITY_PROFILE,
            "allow_fallback": False,
            "maximum_fallbacks": 0,
            "fallback_policy": "NONE",
            "determinism_required": False,
        },
        "postprocess_hints": [],
        "quality_checks": [],
        "reproducibility": {
            "seed": seed,
            "seed_source": "SYSTEM_GENERATED",
            "determinism": "BEST_EFFORT",
            "parameter_snapshot": {},
            "required_runtime_features": ["mask-guidance"],
            "minimum_backend_contract_version": "1.0.0",
            "environment_fingerprint_policy": "RUNTIME_AND_MODEL",
            "allow_backend_parameter_translation": False,
        },
        "inheritance_chain": [],
        "composition": {"components": [], "conflict_policy": "ERROR_ON_CONFLICT"},
        "provenance": {
            "created_by": principal_id,
            "compiler_id": "quick-edit-direct-compiler",
            "compiler_version": "1.0.0",
            "source_request_id": f"req_{request_id}",
            "correlation_id": correlation_id,
            "sensitivity": "NORMAL",
        },
        "compatibility": {
            "minimum_reader_version": "2.0.0",
            "minimum_compiler_version": "1.0.0",
            "minimum_backend_contract_version": "1.0.0",
            "compatible_template_major": 1,
            "legacy_source_version": None,
            "deprecated_fields_used": [],
            "forward_compatibility_mode": "STRICT",
        },
        "integrity": {
            "canonicalization": "RFC8785-JCS",
            "hash_algorithm": "SHA-256",
            "payload_hash": "0" * 64,
            "covered_fields": _COVERED_FIELDS,
            "excluded_fields": ["/integrity/payload_hash", "/integrity/signature"],
            "signature_required": False,
        },
        "extensions": {},
        "created_at": _iso(created_at),
        "expires_at": None,
    }
    bundle["integrity"]["payload_hash"] = bundle_payload_hash(bundle)
    return bundle


_COVERED_FIELDS = [
    f"/{name}"
    for name in [
        "schema_version",
        "kind",
        "prompt_bundle_id",
        "revision",
        "tenant_id",
        "organization_id",
        "project_id",
        "template_ref",
        "prompts",
        "slots",
        "inputs",
        "policy_snapshots",
        "routing_hints",
        "postprocess_hints",
        "quality_checks",
        "reproducibility",
        "inheritance_chain",
        "composition",
        "provenance",
        "compatibility",
        "created_at",
        "expires_at",
        "extensions",
    ]
] + [
    "/integrity/canonicalization",
    "/integrity/hash_algorithm",
    "/integrity/covered_fields",
    "/integrity/excluded_fields",
    "/integrity/signature_required",
]


def build_execution_plan(
    *,
    tenant_id: str,
    organization_id: str,
    project_id: str,
    request_id: str,
    planner_result: Mapping[str, Any],
    bundle_id: str,
    bundle_hash: str,
    routing_decision_id: str,
    policy_snapshot_ids: Sequence[str],
    created_at: datetime,
    hash_plan: Callable[[dict[str, Any]], str],
) -> dict[str, Any]:
    """ExecutionPlan (ADR-031): plan(direct) -> mask.segment -> prompt.compile -> image.edit.

    Materialized only AFTER the EditRouter admitted the edit: ``routing_decision_id`` is the
    real decision id and ``policy_snapshot_ids`` are the PromptBundle's real snapshot ids.
    """
    route_id = routing_decision_id
    plan: dict[str, Any] = {
        "schema_version": "1.0.0",
        "plan_id": "plan_" + sha256_hex(f"{request_id}|{bundle_hash}")[:24],
        "plan_version": 1,
        "workflow_run_id": f"run_{request_id}",
        "tenant_id": schema_tenant_id(tenant_id),
        "organization_id": organization_id,
        "project_id": project_id,
        "operations_dag": [
            {"operation_id": "op_plan_0001", "depends_on": []},
            {"operation_id": "op_mask_0001", "depends_on": ["op_plan_0001"]},
            {"operation_id": "op_compile_0001", "depends_on": ["op_plan_0001", "op_mask_0001"]},
            {"operation_id": "op_edit_0001", "depends_on": ["op_mask_0001", "op_compile_0001"]},
        ],
        "routing_decisions": [route_id],
        "provider_policy_snapshot_ids": list(policy_snapshot_ids),
        "quality_gate_ids": ["qg_quick_edit_outside_mask"],
        "retry_policy": {"maximum_attempts": 1, "backoff_strategy": "EXPONENTIAL_JITTER"},
        "cancellation_policy": {
            "cooperative": True,
            "checkpoints": ["BEFORE_MODEL_LOAD", "BEFORE_INFERENCE", "BEFORE_PUBLICATION"],
        },
        "created_at": _iso(created_at),
        "plan_hash": "0" * 64,
    }
    plan["plan_hash"] = hash_plan(plan)
    return {
        "plan": plan,
        "planner_result_ref": {
            "planner_result_id": planner_result["planner_result_id"],
            "planner_result_hash": sha256_hex(canonical_json(planner_result)),
            "visual_context_required": False,
        },
        "operations": [
            {
                "operation_id": "op_plan_0001",
                "capability_id": "image.plan.v1",
                "input_artifact_kinds": [],
                "output_artifact_kind": "PLANNER_RESULT",
                "model_manifest_id": DIRECT_MODEL_MANIFEST_ID,
                "queue": "ai-planning",
                "required_vram_mb": 0,
            },
            {
                "operation_id": "op_mask_0001",
                "capability_id": "mask.segment.v1",
                "input_artifact_kinds": ["PLANNER_RESULT"],
                "output_artifact_kind": "MASK_ARTIFACT",
                "model_manifest_id": USER_MASK_MODEL_MANIFEST_ID,
                "queue": "ai-segmentation",
                "required_vram_mb": 0,
            },
            {
                "operation_id": "op_compile_0001",
                "capability_id": "prompt.compile.v1",
                "input_artifact_kinds": ["PLANNER_RESULT", "MASK_ARTIFACT"],
                "output_artifact_kind": "PROMPT_BUNDLE",
                "prompt_bundle_id": bundle_id,
                "queue": "ai-planning",
                "required_vram_mb": 0,
            },
            {
                "operation_id": "op_edit_0001",
                "capability_id": "image.edit.v1",
                "input_artifact_kinds": ["MASK_ARTIFACT", "PROMPT_BUNDLE"],
                "output_artifact_kind": "IMAGE_ARTIFACT",
                "routing_decision_id": route_id,
                "prompt_bundle_id": bundle_id,
                "model_manifest_id": QWEN_MODEL_MANIFEST_ID,
                "queue": "ai-editing",
                "required_vram_mb": 16384,
            },
        ],
        "quality_gates": {"calls_router": False},
        "replanning": {
            "mutates_existing_plan": False,
            "new_version_required": True,
            "new_hash_required": True,
        },
    }


@dataclass(frozen=True)
class SchemaValidators:
    """Injected structural validators (the adapters own the JSON Schemas)."""

    planner_result: Callable[[dict[str, Any]], None]
    prompt_bundle: Callable[[dict[str, Any]], None]
    execution_plan: Callable[[dict[str, Any]], None]
    hash_plan: Callable[[dict[str, Any]], str]


class QuickEditPromptStage:
    """PromptStage: checks the mask capability in the registry, builds plan and bundle."""

    def __init__(
        self,
        validators: SchemaValidators,
        registry: Sequence[Capability] | None = None,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._v = validators
        self._registry = tuple(registry) if registry is not None else registered_capabilities()
        self._now = now

    def require_registered_mask(self, tenant_id: str, mask: Any) -> Capability:
        """The materialized mask must come from a backend published for mask.segment.v1."""
        query = CapabilityQuery(
            "mask.segment.v1",
            tenant_id,
            ("APPROVED",),
            ("EXPERIMENTAL",),
            0,
            max(1, mask.width * mask.height),
            ("RASTER", "MASK"),
        )
        for capability in self._registry:
            # EXPERIMENTAL is never "productive" for the generic filter; mask.segment.v1 is
            # admitted as EXPERIMENTAL on purpose (no model, no network), every other
            # exclusion reason (operation, license, size, modality, tenant) still applies.
            reasons = set(exclusion_reasons(capability, query))
            if (
                capability.production_status == "EXPERIMENTAL"
                and reasons <= {"PRODUCTION_STATUS"}
                and capability.capability_manifest_id == mask.capability_manifest_id
                and capability.backend_id == mask.backend_id
                and capability.model_manifest_id == mask.model_manifest_id
            ):
                return capability
        raise MaskCapabilityNotRegisteredError("mask backend is not registered for this tenant")

    def compile(
        self,
        request: Any,
        planner_result: Mapping[str, Any],
        mask: Any,
        license: Any,
        seed: int,
        index: int,
    ) -> Any:  # structurally the Editing CompiledPrompt (no cross-context import)
        del index
        self._v.planner_result(dict(planner_result))
        prov = planner_result["provenance"]
        if (prov["planner_backend_id"], prov["model_manifest_id"], prov["fallback_used"]) != (
            DIRECT_PLANNER_BACKEND_ID,
            DIRECT_MODEL_MANIFEST_ID,
            False,
        ):
            raise QuickEditAIError("planner result was not produced by the direct planner")
        self.require_registered_mask(request.tenant_id, mask)
        created = self._now()
        bundle = compile_prompt_bundle(
            tenant_id=request.tenant_id,
            organization_id=request.organization_id,
            project_id=request.project_id,
            principal_id=request.principal_id,
            request_id=request.request_id,
            correlation_id=request.correlation_id or request.request_id,
            instruction=request.instruction.strip(),
            base_id=request.base.base_id,
            base_sha256=request.base.sha256,
            mask_sha256=hashlib.sha256(mask.data).hexdigest(),
            seed=seed,
            policy_version=license.policy_version,
            attestation_id=license.attestation_id,
            created_at=created,
        )
        self._v.prompt_bundle(bundle)
        return CompiledPrompt(
            bundle=bundle,
            content_hash=bundle["integrity"]["payload_hash"],
        )


@dataclass(frozen=True)
class CompiledPrompt:
    bundle: Mapping[str, Any]
    content_hash: str


@dataclass(frozen=True)
class EditResult:
    image: bytes
    backend_id: str
    model_version: str
    routing_decision_hash: str
    audit_id: str
    plan: Mapping[str, Any]
    plan_hash: str
    kind: str = "OK"


@dataclass(frozen=True)
class EditRefusal:
    reason_codes: tuple[str, ...]
    refusal_hash: str
    audit_id: str
    kind: str = "REFUSED"


@dataclass(frozen=True)
class EditFailure:
    reason_code: str
    kind: str = "FAILED"


class QuickEditEditStage:
    """EditStage: EditRouter -> image.edit.v1 backend -> RouterAudit.

    The refusal of the router is returned as ``EditRefusal`` (and audited). There is no
    fallback here, no mock backend and no broad ``except``: only the backend response decides.
    """

    def __init__(
        self,
        *,
        records: RoutingRecordPort,
        audit: RouterAuditService,
        registration_for: Callable[[str], ModelRegistration | None],
        backend_factory: Callable[[int], AIBackend],
        validators: SchemaValidators,
        registry: Sequence[Capability] | None = None,
        vram_budget_mb: int = DEFAULT_VRAM_BUDGET_MB,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._now = now
        self._records, self._audit = records, audit
        self._registration_for, self._backend_factory = registration_for, backend_factory
        self._v = validators
        self._registry = tuple(registry) if registry is not None else registered_capabilities()
        self._budget = vram_budget_mb

    def edit(
        self,
        request: Any,
        mask: Any,
        compiled: Any,
        license: Any,
        seed: int,
        planner_result: Mapping[str, Any],
    ) -> EditResult | EditRefusal | EditFailure:
        bundle = dict(compiled.bundle)
        self._v.prompt_bundle(bundle)
        tenant = schema_tenant_id(request.tenant_id)
        candidates = tuple(
            EditCandidate(c, self._registration_for(c.model_manifest_id), bool(license.allowed))
            for c in self._registry
            if "image.edit.v1" in c.supported_operations
        )
        routing_request = EditRoutingRequest(
            tenant_id=tenant,
            query=CapabilityQuery(
                operation="image.edit.v1",
                tenant_id=tenant,
                license_status=("APPROVED",),
                production_status=("CANARY", "PRODUCTION"),
                required_vram_mb=self._budget,
                maximum_pixels=request.base.width * request.base.height,
                supported_modalities=("TEXT", "MASK", "RASTER"),
            ),
            fallback_limit=FallbackLimit(bundle["prompt_bundle_id"], 0),
            allow_fallback=False,
            # Each flag is True only because the corresponding check ran (or raised) upstream.
            editor_preconditions=dict.fromkeys(EDITOR_PRECONDITIONS, True),
            allowed_quality_profiles=(QUALITY_PROFILE,),
            records=self._records,
        )
        routed = route(routing_request, candidates)
        stored = self._audit.record(
            routed,
            project_id=request.project_id,
            correlation_id=request.correlation_id or request.request_id,
        )
        audit_id = str(stored.id)
        if not isinstance(routed, RoutedEdit):
            return EditRefusal(routed.reason_codes, routed.refusal_hash, audit_id)
        if routed.admission["decision"]["effective_model_manifest_id"] != QWEN_MODEL_MANIFEST_ID:
            return EditFailure("BACKEND_MISMATCH")
        # ADR-031: the immutable plan exists only after admission and before any pixel edit,
        # referencing the REAL routing decision and the PromptBundle's REAL policy snapshots.
        record = build_execution_plan(
            tenant_id=request.tenant_id,
            organization_id=request.organization_id,
            project_id=request.project_id,
            request_id=f"{request.request_id}_{seed}",
            planner_result=planner_result,
            bundle_id=bundle["prompt_bundle_id"],
            bundle_hash=bundle["integrity"]["payload_hash"],
            routing_decision_id=routed.decision.routing_decision_id,
            policy_snapshot_ids=[p["policy_snapshot_id"] for p in bundle["policy_snapshots"]],
            created_at=self._now(),
            hash_plan=self._v.hash_plan,
        )
        self._v.execution_plan(record)
        backend = self._backend_factory(seed)
        height, width = request.base.height, request.base.width
        patch = np.frombuffer(request.base.data, dtype=np.uint8).reshape(height, width, 3)
        mask_array = np.frombuffer(mask.data, dtype=np.uint8).reshape(height, width).astype(bool)
        payload = {"patch": patch.copy(), "mask": mask_array, "prompt_bundle": bundle}
        response = backend.execute(
            BackendRequest(
                "execute", request.request_id, tenant, f"{request.request_id}:{seed}", payload
            )
        )
        if response.status != "OK":
            return EditFailure(response.reason_code or "BACKEND_FAILED")
        check = backend.validate(
            BackendRequest(
                "validate",
                request.request_id,
                tenant,
                None,
                {"image": response.payload["image"], "patch": patch, "mask": mask_array},
            )
        )
        if check.status != "OK":
            return EditFailure(check.reason_code or "OUTPUT_INVALID")
        image = np.ascontiguousarray(response.payload["image"], dtype=np.uint8).tobytes()
        return EditResult(
            image=image,
            backend_id=str(response.payload["backend_id"]),
            model_version=str(response.payload["model_version"]),
            routing_decision_hash=routed.decision.decision_hash,
            audit_id=audit_id,
            plan=record,
            plan_hash=record["plan"]["plan_hash"],
        )
