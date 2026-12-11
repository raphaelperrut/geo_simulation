"""GEO-1001 EditRouter: deterministic routing of image.edit.v1 (ADR-029/030/081/087).

Scope: one operation (image.edit.v1) and the editor stage only. No dispatcher, storage,
audit persistence (GEO-1004), operation x backend matrix (GEO-1002) or Qwen adapter
(GEO-1202). Inputs are in-memory snapshots; no other context is imported (the
ProviderPolicy arrives as the already resolved boolean ``policy_valid``).

Fixed elimination order (each candidate keeps every reason it fails):
1. Capability Registry (``exclusion_reasons``; EXPERIMENTAL is never productive).
2. ModelManifest (``execution_eligible`` and ``checkpoint_hash``).
3. ProviderPolicy (``policy_valid``).
4. Quality profile (allowed profiles of the request).

Deterministic policy after the filter: total stable order by production_status
(PRODUCTION before CANARY), then backend_id ascending, then capability_manifest_id
ascending. Same input and configuration give the same candidate_order and decision_hash.

Qwen-Image-Edit-2511 is EXPERIMENTAL and ``execution_eligible=false`` while the checkpoint
pin is pending (ADR-087), so it is never selected for real execution and the reasons are
recorded. Fallback is explicit: bounded by the PromptBundle limit, always recorded in
history with reason codes, and an EXPERIMENTAL backend never replaces production.
A refusal is a distinct type (RoutingRefusal), never a fabricated RoutingDecision.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.domain.capability_registry import (
    Capability,
    CapabilityQuery,
    exclusion_reasons,
)
from contexts.ai.domain.routing import (
    EXPERIMENTAL,
    PRODUCTION,
    FallbackLimit,
    RejectedCandidate,
    RoutingDecision,
    editor_eligible,
)

OPERATION = "image.edit.v1"
STAGE = "editor"
SCHEMA_VERSION = "1.0.0"
INITIAL_BACKEND_MODEL_ID = "Qwen/Qwen-Image-Edit-2511"
ELIMINATION_ORDER = ("CAPABILITY", "MODEL_MANIFEST", "PROVIDER_POLICY", "QUALITY_PROFILE")

_STATUS_RANK = {PRODUCTION: 0, "CANARY": 1}


@dataclass(frozen=True)
class RoutingRecordPort:
    """Local port (application must not import adapters): the caller injects the published
    routing-record functions (hash, record -> decision, stage check)."""

    compute_decision_hash: Callable[[dict[str, Any]], str]
    decision_from_record: Callable[[str, dict[str, Any]], RoutingDecision]
    check_stage: Callable[[str, dict[str, Any], FallbackLimit], None]


@dataclass(frozen=True)
class EditCandidate:
    """Snapshot of one candidate: capability, local manifest projection and policy flag."""

    capability: Capability
    registration: ModelRegistration | None
    policy_valid: bool


@dataclass(frozen=True)
class EditRoutingRequest:
    tenant_id: str
    query: CapabilityQuery
    fallback_limit: FallbackLimit  # published by the PromptBundle
    allow_fallback: bool
    editor_preconditions: Mapping[str, Any]
    allowed_quality_profiles: tuple[str, ...]
    records: RoutingRecordPort


@dataclass(frozen=True)
class RoutedEdit:
    """Decision plus the admission record (hash input) it was projected from."""

    decision: RoutingDecision
    admission: dict[str, Any]
    candidates: tuple[EditCandidate, ...]
    request: EditRoutingRequest


@dataclass(frozen=True)
class RoutingRefusal:
    """Explicit refusal: no candidate may run. Not a RoutingDecision."""

    tenant_id: str
    operation: str
    reason_codes: tuple[str, ...]
    rejected_candidates: tuple[RejectedCandidate, ...]
    refusal_hash: str


def manifest_reasons(registration: ModelRegistration | None) -> tuple[str, ...]:
    if registration is None:
        return ("MODEL_MANIFEST_MISSING",)
    reasons: list[str] = []
    if not registration.execution_eligible:
        reasons.append("MANIFEST_EXECUTION_INELIGIBLE")
    if not registration.checkpoint_hash:
        reasons.append("PENDING_CHECKPOINT_PIN")
    return tuple(reasons)


def candidate_reasons(candidate: EditCandidate, request: EditRoutingRequest) -> tuple[str, ...]:
    """All reasons in the documented elimination order; empty means eligible."""
    reasons = [f"CAPABILITY_{r}" for r in exclusion_reasons(candidate.capability, request.query)]
    reasons.extend(manifest_reasons(candidate.registration))
    if not candidate.policy_valid:
        reasons.append("PROVIDER_POLICY_INVALID")
    if candidate.capability.quality_profile not in request.allowed_quality_profiles:
        reasons.append("QUALITY_PROFILE_NOT_ALLOWED")
    return tuple(reasons)


def _sort_key(candidate: EditCandidate) -> tuple[int, str, str]:
    cap = candidate.capability
    return (_STATUS_RANK[cap.production_status], cap.backend_id, cap.capability_manifest_id)


def _refusal(
    request: EditRoutingRequest,
    reasons: Iterable[str],
    rejected: tuple[RejectedCandidate, ...],
) -> RoutingRefusal:
    codes = tuple(reasons)
    body: dict[str, Any] = {
        "tenant_id": request.tenant_id,
        "operation": OPERATION,
        "reason_codes": list(codes),
        "rejected_candidates": [
            {"candidate_id": r.candidate_id, "reason_codes": list(r.reason_codes)} for r in rejected
        ],
    }
    return RoutingRefusal(
        request.tenant_id, OPERATION, codes, rejected, request.records.compute_decision_hash(body)
    )


def _build(
    request: EditRoutingRequest,
    candidates: tuple[EditCandidate, ...],
    order: tuple[EditCandidate, ...],
    rejected: tuple[RejectedCandidate, ...],
    selected: EditCandidate,
    history: tuple[str, ...],
    reasons: tuple[str, ...],
) -> RoutedEdit:
    limit = request.fallback_limit
    if not request.allow_fallback:  # contract: no fallback allowed means limit 0
        limit = FallbackLimit(limit.prompt_bundle_id, 0)
    status = {c.capability.capability_manifest_id: c.capability.production_status for c in order}
    decision: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "tenant_id": request.tenant_id,
        "operation": OPERATION,
        "candidate_order": [c.capability.capability_manifest_id for c in order],
        "selected_candidate": selected.capability.capability_manifest_id,
        "rejected_candidates": sorted(
            (
                {"candidate_id": r.candidate_id, "reason_codes": list(r.reason_codes)}
                for r in rejected
            ),
            key=lambda r: str(r["candidate_id"]),
        ),
        "allow_fallback": request.allow_fallback,
        "maximum_fallbacks": limit.maximum_fallbacks,
        "effective_backend_id": selected.capability.capability_manifest_id,
        "effective_model_manifest_id": selected.capability.model_manifest_id,
        "backend_changed_by_fallback": bool(history),
        "fallback_history": list(history),
    }
    records = request.records
    digest = records.compute_decision_hash(decision)
    decision["decision_hash"] = digest
    decision["routing_decision_id"] = f"edit-{digest[:32]}"
    admission = {
        "decision": decision,
        "candidate_production_status": status,
        "fallback_reason_codes": list(reasons),
    }
    records.check_stage(STAGE, admission, limit)
    return RoutedEdit(
        records.decision_from_record(STAGE, admission), admission, candidates, request
    )


def route(
    request: EditRoutingRequest, candidates: Iterable[EditCandidate]
) -> RoutedEdit | RoutingRefusal:
    """Eliminate, order deterministically, select the first; refuse explicitly otherwise."""
    pool = tuple(candidates)
    if request.query.operation != OPERATION:
        return _refusal(request, ("OPERATION_NOT_SUPPORTED",), ())
    if request.fallback_limit.prompt_bundle_id == "" or not editor_eligible(
        request.editor_preconditions
    ):
        return _refusal(request, ("EDITOR_PRECONDITIONS_NOT_MET",), ())
    rejected: list[RejectedCandidate] = []
    kept: list[EditCandidate] = []
    for candidate in pool:
        reasons = candidate_reasons(candidate, request)
        if reasons:
            rejected.append(RejectedCandidate(candidate.capability.capability_manifest_id, reasons))
        else:
            kept.append(candidate)
    rejected_t = tuple(sorted(rejected, key=lambda r: r.candidate_id))
    if not kept:
        return _refusal(request, ("NO_ELIGIBLE_CANDIDATE",), rejected_t)
    order = tuple(sorted(kept, key=_sort_key))
    return _build(request, pool, order, rejected_t, order[0], (), ())


def fall_back(routed: RoutedEdit, reason_code: str) -> RoutedEdit | RoutingRefusal:
    """Explicit, bounded fallback to the next ordered candidate, recorded with its reason."""
    request = routed.request
    d = routed.admission["decision"]
    if not request.allow_fallback:
        return _refusal(request, ("FALLBACK_NOT_ALLOWED",), routed.decision.rejected_candidates)
    history = tuple(d["fallback_history"])
    if len(history) >= request.fallback_limit.maximum_fallbacks:
        return _refusal(request, ("FALLBACK_LIMIT_REACHED",), routed.decision.rejected_candidates)
    by_id = {c.capability.capability_manifest_id: c for c in routed.candidates}
    order = tuple(by_id[i] for i in d["candidate_order"])
    current = order.index(by_id[d["selected_candidate"]])
    primary = order[0].capability.production_status
    for nxt in order[current + 1 :]:
        if nxt.capability.production_status == EXPERIMENTAL and primary == PRODUCTION:
            continue
        reasons = (*routed.admission["fallback_reason_codes"], reason_code)
        return _build(
            request,
            routed.candidates,
            order,
            routed.decision.rejected_candidates,
            nxt,
            (*history, nxt.capability.capability_manifest_id),
            reasons,
        )
    return _refusal(request, ("NO_FALLBACK_CANDIDATE",), routed.decision.rejected_candidates)


__all__ = [
    "ELIMINATION_ORDER",
    "INITIAL_BACKEND_MODEL_ID",
    "OPERATION",
    "EditCandidate",
    "EditRoutingRequest",
    "RoutedEdit",
    "RoutingRecordPort",
    "RoutingRefusal",
    "candidate_reasons",
    "fall_back",
    "manifest_reasons",
    "route",
]
