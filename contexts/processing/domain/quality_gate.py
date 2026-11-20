"""FOUND-0043: Quality Gate contract value objects for Processing (ADR-032).

Frozen dataclasses mirror the shared quality-gate schema 1:1 plus persistence fields. Metric names,
operators, categories and policies are the shared enums; no metric and no threshold value is defined
here. ``category`` is an attribute of Metric, never a subclass. No evaluator, scheduler or storage.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

_UUID_V7 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
SCHEMA_VERSION = "1.0.0"


class MetricName(Enum):
    OUTSIDE_MASK_CHANGE = "outside_mask_change"
    ALPHA_LEAKAGE = "alpha_leakage"
    EDGE_CONTINUITY = "edge_continuity"
    PROMPT_ADHERENCE = "prompt_adherence"
    RUNTIME_SECONDS = "runtime_seconds"
    PEAK_VRAM_MB = "peak_vram_mb"
    CONTEXT_CHANGE = "context_change"
    STRUCTURAL_PRESERVATION = "structural_preservation"
    SCALE_CONSISTENCY = "scale_consistency"
    REPETITIVE_TEXTURE_SCORE = "repetitive_texture_score"
    SHADOW_CONSISTENCY = "shadow_consistency"
    BORDER_CONTINUITY = "border_continuity"
    SEED_STABILITY = "seed_stability"
    BLIND_HUMAN_SCORE = "blind_human_score"
    REJECTION_RATE = "rejection_rate"


class Operator(Enum):
    LT = "LT"
    LTE = "LTE"
    GT = "GT"
    GTE = "GTE"
    EQ = "EQ"


class Category(Enum):
    TECHNICAL = "TECHNICAL"
    SEMANTIC = "SEMANTIC"
    OPERATIONAL = "OPERATIONAL"


class BlockingPolicy(Enum):
    BLOCK_ON_ANY_FAILURE = "BLOCK_ON_ANY_FAILURE"
    BLOCK_ON_CRITICAL = "BLOCK_ON_CRITICAL"
    ADVISORY = "ADVISORY"


class HumanReviewPolicy(Enum):
    NEVER = "NEVER"
    OPTIONAL = "OPTIONAL"
    REQUIRED = "REQUIRED"
    BLIND_REQUIRED = "BLIND_REQUIRED"


def _uuid7(value: str, name: str) -> None:
    if not _UUID_V7.match(value):
        raise ValueError(f"{name} must be a UUIDv7")


def _aware(value: datetime, name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")


def _id(value: str, name: str) -> None:
    if not 8 <= len(value) <= 128:
        raise ValueError(f"{name} length must be within 8..128")


@dataclass(frozen=True)
class Threshold:
    """Operator + number as declared by an approved gate; never defaulted."""

    operator: Operator
    value: float

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not isinstance(self.value, int | float):
            raise ValueError("threshold must be a number")

    def passes(self, observed: float) -> bool:
        return {
            Operator.LT: observed < self.value,
            Operator.LTE: observed <= self.value,
            Operator.GT: observed > self.value,
            Operator.GTE: observed >= self.value,
            Operator.EQ: observed == self.value,
        }[self.operator]


@dataclass(frozen=True)
class Metric:
    metric: MetricName
    operator: Operator
    threshold: float
    category: Category

    def __post_init__(self) -> None:
        if not isinstance(self.metric, MetricName):
            raise ValueError("metric must be a MetricName")
        if not isinstance(self.operator, Operator):
            raise ValueError("operator must be an Operator")
        if not isinstance(self.category, Category):
            raise ValueError("category must be a Category")
        Threshold(self.operator, self.threshold)

    def as_threshold(self) -> Threshold:
        return Threshold(self.operator, self.threshold)


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    kind: str
    sha256: str
    collected_at: datetime

    def __post_init__(self) -> None:
        _uuid7(self.evidence_id, "evidence_id")
        if not self.kind:
            raise ValueError("kind must not be empty")
        if not _SHA256.match(self.sha256):
            raise ValueError("sha256 must be 64 lowercase hex chars")
        _aware(self.collected_at, "collected_at")


@dataclass(frozen=True)
class Override:
    """Actor, role and a justification bound to an Evidence record (never a free string)."""

    override_id: str
    actor_id: str
    role: str
    justification_evidence_id: str
    created_at: datetime

    def __post_init__(self) -> None:
        _uuid7(self.override_id, "override_id")
        _uuid7(self.actor_id, "actor_id")
        _uuid7(self.justification_evidence_id, "justification_evidence_id")
        if not self.role:
            raise ValueError("role must not be empty")
        _aware(self.created_at, "created_at")


@dataclass(frozen=True)
class QualityGate:
    """Persisted gate: shared quality-gate fields + tenancy, lineage, version and timestamps."""

    quality_gate_id: str
    name: str
    gate_version: str
    metrics: tuple[Metric, ...]
    blocking_policy: BlockingPolicy
    human_review_policy: HumanReviewPolicy
    evidence_required: tuple[str, ...]
    tenant_id: str
    organization_id: str
    project_id: str
    correlation_id: str
    version: int
    created_at: datetime
    updated_at: datetime
    override_allowed: bool = False
    override_roles: tuple[str, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    overrides: tuple[Override, ...] = ()

    def __post_init__(self) -> None:
        _id(self.quality_gate_id, "quality_gate_id")
        _id(self.correlation_id, "correlation_id")
        for name in ("tenant_id", "organization_id", "project_id"):
            _uuid7(getattr(self, name), name)
        if not self.metrics:
            raise ValueError("metrics must not be empty")
        if self.version < 1:
            raise ValueError("version must be >= 1")
        if not isinstance(self.override_allowed, bool):
            raise ValueError("override_allowed must be a boolean")
        _aware(self.created_at, "created_at")
        _aware(self.updated_at, "updated_at")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at must not precede created_at")
        # Blind human review is expressed only by shared metrics/policy; it requires evidence.
        if (
            self.human_review_policy is HumanReviewPolicy.BLIND_REQUIRED
            and not self.evidence_required
        ):
            raise ValueError("BLIND_REQUIRED requires non-empty evidence_required")
        ids = {e.evidence_id for e in self.evidence}
        if len(ids) != len(self.evidence):
            raise ValueError("duplicate evidence_id")
        if any(e.kind not in self.evidence_required for e in self.evidence):
            raise ValueError("evidence kind is not in evidence_required")
        if self.overrides and not self.override_allowed:
            raise ValueError("overrides are not allowed by this gate")
        for o in self.overrides:
            if o.role not in self.override_roles:
                raise ValueError("override role is not in override_roles")
            if o.justification_evidence_id not in ids:
                raise ValueError("override justification must reference an Evidence record")

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> "QualityGate":
        """Project an already schema-valid record into the frozen value; ValueError otherwise."""
        try:
            gate = record["quality_gate"]
            return cls(
                quality_gate_id=gate["quality_gate_id"],
                name=gate["name"],
                gate_version=gate["version"],
                metrics=tuple(
                    Metric(
                        MetricName(m["metric"]),
                        Operator(m["operator"]),
                        m["threshold"],
                        Category(m["category"]),
                    )
                    for m in gate["metrics"]
                ),
                blocking_policy=BlockingPolicy(gate["blocking_policy"]),
                human_review_policy=HumanReviewPolicy(gate["human_review_policy"]),
                evidence_required=tuple(gate["evidence_required"]),
                override_allowed=gate.get("override_allowed", False),
                override_roles=tuple(gate.get("override_roles", ())),
                tenant_id=record["tenant_id"],
                organization_id=record["organization_id"],
                project_id=record["project_id"],
                correlation_id=record["lineage"]["correlation_id"],
                version=record["version"],
                created_at=datetime.fromisoformat(record["created_at"]),
                updated_at=datetime.fromisoformat(record["updated_at"]),
                evidence=tuple(
                    Evidence(
                        e["evidence_id"],
                        e["kind"],
                        e["sha256"],
                        datetime.fromisoformat(e["collected_at"]),
                    )
                    for e in record["evidence"]
                ),
                overrides=tuple(
                    Override(
                        o["override_id"],
                        o["actor_id"],
                        o["role"],
                        o["justification_evidence_id"],
                        datetime.fromisoformat(o["created_at"]),
                    )
                    for o in record["overrides"]
                ),
            )
        except (KeyError, TypeError) as exc:
            raise ValueError(f"invalid quality gate record: {exc}") from exc
