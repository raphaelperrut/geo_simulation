"""Routing Contract domain: frozen values for deterministic, auditable admission.

Model-agnostic: stages are planner, segmenter and editor; no backend or model
type is imported. The fallback limit is owned by the PromptBundle.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

STAGES = ("planner", "segmenter", "editor")
EDITOR_PRECONDITIONS = (
    "planner_result_valid",
    "policy_valid",
    "capability_valid",
    "schema_valid",
    "mask_artifact_valid",
    "prompt_bundle_valid",
)
EXPERIMENTAL = "EXPERIMENTAL"
PRODUCTION = "PRODUCTION"
LIMIT_SOURCE = "PROMPT_BUNDLE"


@dataclass(frozen=True)
class RejectedCandidate:
    """Candidate eliminated before the deterministic policy, with its reason codes."""

    candidate_id: str
    reason_codes: tuple[str, ...]


@dataclass(frozen=True)
class FallbackLimit:
    """Fallback limit as published by the PromptBundle."""

    prompt_bundle_id: str
    maximum_fallbacks: int

    def __post_init__(self) -> None:
        if not 0 <= self.maximum_fallbacks <= 3:
            raise ValueError("maximum_fallbacks out of range")


@dataclass(frozen=True)
class RoutingDecision:
    """Immutable projection of one stage decision."""

    stage: str
    routing_decision_id: str
    tenant_id: str
    candidate_order: tuple[str, ...]
    selected_candidate: str
    rejected_candidates: tuple[RejectedCandidate, ...]
    allow_fallback: bool
    maximum_fallbacks: int
    effective_backend_id: str
    backend_changed_by_fallback: bool
    fallback_history: tuple[str, ...]
    fallback_reason_codes: tuple[str, ...]
    decision_hash: str

    def __post_init__(self) -> None:
        if self.stage not in STAGES:
            raise ValueError("unsupported stage")
        if self.selected_candidate not in self.candidate_order:
            raise ValueError("selected candidate must be in candidate_order")
        if any(r.candidate_id in self.candidate_order for r in self.rejected_candidates):
            raise ValueError("rejected candidate cannot be ordered")


def editor_eligible(preconditions: Mapping[str, Any]) -> bool:
    """Editor is eligible only when every precondition is exactly True."""
    return all(preconditions.get(name) is True for name in EDITOR_PRECONDITIONS)
