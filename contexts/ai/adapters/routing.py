"""Structural validation and binding checks for the Routing contract.

No dispatcher, storage or workflow. The shared routing and capability schemas
are reused by $ref; the decision_hash is recomputed deterministically.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.domain.routing import (
    EXPERIMENTAL,
    LIMIT_SOURCE,
    PRODUCTION,
    STAGES,
    FallbackLimit,
    RejectedCandidate,
    RoutingDecision,
    editor_eligible,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0039_materializar_routing_contract.json"
_SCHEMAS = ("routing.schema.json", "capability-registry.schema.json")


def load_registry() -> Any:
    """Registry with the shared routing and capability schemas (reused, not redeclared)."""
    from referencing import Registry, Resource

    registry: Any = Registry()
    for name in _SCHEMAS:
        schema = json.loads((PUBLIC / "schemas" / name).read_text())
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
    return registry


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def compute_decision_hash(decision: dict[str, Any]) -> str:
    """SHA-256 of the canonical decision without decision_hash/created_at/routing_decision_id.

    Same input and configuration yield the same order and the same hash.
    """
    body = {
        k: v
        for k, v in decision.items()
        if k not in {"decision_hash", "created_at", "routing_decision_id"}
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def decision_from_record(stage: str, admission: dict[str, Any]) -> RoutingDecision:
    """Project an already schema-valid stage admission into the frozen domain value."""
    d = admission["decision"]
    return RoutingDecision(
        stage=stage,
        routing_decision_id=d["routing_decision_id"],
        tenant_id=d["tenant_id"],
        candidate_order=tuple(d["candidate_order"]),
        selected_candidate=d["selected_candidate"],
        rejected_candidates=tuple(
            RejectedCandidate(r["candidate_id"], tuple(r["reason_codes"]))
            for r in d["rejected_candidates"]
        ),
        allow_fallback=d["allow_fallback"],
        maximum_fallbacks=d["maximum_fallbacks"],
        effective_backend_id=d["effective_backend_id"],
        backend_changed_by_fallback=d.get("backend_changed_by_fallback", False),
        fallback_history=tuple(d.get("fallback_history", [])),
        fallback_reason_codes=tuple(admission.get("fallback_reason_codes", [])),
        decision_hash=d["decision_hash"],
    )


def validate_routing_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce routing semantics (ADR-081)."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator(
        load_contract(), registry=load_registry(), format_checker=backend_format_checker()
    ).validate(record)
    if not editor_eligible(record["editor_preconditions"]):
        raise ValueError("editor not eligible: preconditions not all valid")
    if record["prompt_bundle"]["limit_source"] != LIMIT_SOURCE:
        raise ValueError("fallback limit must come from the PromptBundle")
    limit = FallbackLimit(
        record["prompt_bundle"]["prompt_bundle_id"], record["prompt_bundle"]["maximum_fallbacks"]
    )
    tenants = {record["admissions"][s]["decision"]["tenant_id"] for s in STAGES}
    if len(tenants) != 1:
        raise ValueError("stages must share one tenant")
    for stage in STAGES:
        check_stage(stage, record["admissions"][stage], limit)


def check_stage(stage: str, admission: dict[str, Any], limit: FallbackLimit) -> None:
    """Determinism, rejected candidates, bounded and visible fallback, no experimental swap."""
    decision = admission["decision"]
    view = decision_from_record(stage, admission)
    if decision["decision_hash"] != compute_decision_hash(decision):
        raise ValueError(f"{stage}: decision_hash is not reproducible")
    if view.maximum_fallbacks != limit.maximum_fallbacks:
        raise ValueError(f"{stage}: fallback limit differs from PromptBundle")
    if len(set(view.candidate_order)) != len(view.candidate_order):
        raise ValueError(f"{stage}: duplicate candidates")
    if view.effective_backend_id != view.selected_candidate:
        raise ValueError(f"{stage}: effective backend differs from selected candidate")
    if not view.allow_fallback and (view.maximum_fallbacks or view.backend_changed_by_fallback):
        raise ValueError(f"{stage}: fallback not allowed")
    if len(view.fallback_history) > view.maximum_fallbacks:
        raise ValueError(f"{stage}: fallback history exceeds limit")
    if any(not r.reason_codes for r in view.rejected_candidates):
        raise ValueError(f"{stage}: rejected candidate without reason")
    status = admission["candidate_production_status"]
    if set(status) != set(view.candidate_order):
        raise ValueError(f"{stage}: production status must cover candidate_order")
    primary = view.candidate_order[0]
    if view.backend_changed_by_fallback:
        if view.selected_candidate == primary or not view.fallback_history:
            raise ValueError(f"{stage}: fallback must be recorded in history")
        if view.fallback_history[-1] != view.selected_candidate or not view.fallback_reason_codes:
            raise ValueError(f"{stage}: silent fallback (history/reason missing)")
        if status[view.selected_candidate] == EXPERIMENTAL and status[primary] == PRODUCTION:
            raise ValueError(f"{stage}: experimental backend replaces production")
    else:
        if view.selected_candidate != primary or view.fallback_history:
            raise ValueError(f"{stage}: selection differs from order without fallback flag")
    if status[view.selected_candidate] == EXPERIMENTAL and PRODUCTION in status.values():
        raise ValueError(f"{stage}: experimental selected while production candidate exists")
