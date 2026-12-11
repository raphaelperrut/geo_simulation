"""GEO-1004 Router audit: projects each EditRouter result into an append-only audit record.

Every ``RoutedEdit`` (ROUTED) and every ``RoutingRefusal`` (REFUSED) of GEO-1001 becomes one
``RouterAuditRecord``: chosen engine, reasons, fallbacks, parameters and model version. The
record is written through the local ``RouterAuditSink`` port; application imports neither
adapters nor another context.

Field sources (no value is invented):
- ``operation`` / ``schema_version``: the GEO-1001 constants (``image.edit.v1`` / ``1.0.0``).
- ``decision_hash``: the router ``decision_hash`` (ROUTED) or ``refusal_hash`` (REFUSED); both
  are recomputed over the full canonical payload before the record is built.
- ``effective_model_manifest_id``: the decision body of the admission record.
- ``model_version``: ``ModelRegistration.revision`` (manifest v2) of the effective candidate;
  ``None`` when REFUSED.
- ``project_id`` and ``correlation_id`` do not exist in the router results: the caller (job /
  correlation context) supplies them explicitly. ``tenant_id`` comes from the result itself.
- ``parameters`` is an allowlist of non-sensitive scalars; never a dump of request or decision.

No prompt, pixel, manifest or credential is ever stored. ``created_at`` is assigned by the
database (``now()``), never by the client.
"""

import json
import re
import secrets
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol
from uuid import UUID

from contexts.ai.application.geo_1001_implementar_editrouter import (
    OPERATION,
    SCHEMA_VERSION,
    STAGE,
    RoutedEdit,
    RoutingRecordPort,
    RoutingRefusal,
)
from contexts.ai.domain.routing import RejectedCandidate

OUTCOME_ROUTED = "ROUTED"
OUTCOME_REFUSED = "REFUSED"
MAX_JSON_BYTES = 16_384
PARAMETER_ALLOWLIST = frozenset(
    {
        "stage",
        "prompt_bundle_id",
        "published_maximum_fallbacks",
        "backend_kind",
        "production_status",
        "quality_profile",
        "timeout_profile",
    }
)
_HEX64 = re.compile(r"[0-9a-f]{64}")

ParameterValue = str | int | bool


def new_audit_id() -> UUID:
    """Time-ordered UUIDv7 (RFC 9562); the AI context keeps its own generator."""
    raw = bytearray(int(time.time() * 1000).to_bytes(6, "big") + secrets.token_bytes(10))
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def _require_text(name: str, value: object) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must not be blank")


@dataclass(frozen=True)
class RouterAuditRecord:
    """One audit row. ROUTED carries the engine/model; REFUSED carries only reason codes."""

    id: UUID
    tenant_id: str
    project_id: str
    correlation_id: str
    operation: str
    schema_version: str
    decision_hash: str
    outcome: str
    selected_candidate: str | None
    effective_backend_id: str | None
    effective_model_manifest_id: str | None
    model_version: str | None
    candidate_order: tuple[str, ...]
    rejected_candidates: tuple[RejectedCandidate, ...]
    allow_fallback: bool | None
    maximum_fallbacks: int | None
    fallback_history: tuple[str, ...]
    fallback_reason_codes: tuple[str, ...]
    refusal_reason_codes: tuple[str, ...]
    parameters: Mapping[str, ParameterValue] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.id.version != 7:
            raise ValueError("id must be a UUIDv7")
        for name in ("tenant_id", "project_id", "correlation_id", "schema_version"):
            _require_text(name, getattr(self, name))
        if self.operation != OPERATION:
            raise ValueError("unsupported operation")
        if not _HEX64.fullmatch(self.decision_hash):
            raise ValueError("decision_hash must be a lowercase sha256 hex digest")
        unknown = set(self.parameters) - PARAMETER_ALLOWLIST
        if unknown:
            raise ValueError(f"parameters outside the allowlist: {sorted(unknown)}")
        if any(isinstance(v, float) or v is None for v in self.parameters.values()):
            raise ValueError("parameters must be non-null scalars")
        if self.outcome == OUTCOME_ROUTED:
            required = (
                self.selected_candidate,
                self.effective_backend_id,
                self.effective_model_manifest_id,
                self.model_version,
            )
            for value in required:
                _require_text("ROUTED engine/model field", value)
            if self.allow_fallback is None or self.maximum_fallbacks is None:
                raise ValueError("ROUTED requires the fallback policy")
            if self.selected_candidate not in self.candidate_order:
                raise ValueError("selected candidate must be in candidate_order")
            if self.refusal_reason_codes:
                raise ValueError("ROUTED has no refusal reasons")
        elif self.outcome == OUTCOME_REFUSED:
            engine = (
                self.selected_candidate,
                self.effective_backend_id,
                self.effective_model_manifest_id,
                self.model_version,
                self.allow_fallback,
                self.maximum_fallbacks,
            )
            if any(value is not None for value in engine) or self.candidate_order:
                raise ValueError("REFUSED carries no engine, model or order")
            if not self.refusal_reason_codes:
                raise ValueError("REFUSED requires reason codes")
        else:
            raise ValueError("outcome must be ROUTED or REFUSED")


@dataclass(frozen=True)
class StoredRouterAudit:
    """A persisted record with the database-assigned ``created_at``."""

    record: RouterAuditRecord
    created_at: datetime


class RouterAuditSink(Protocol):
    """Local port: append-only storage of audit records."""

    def append(self, record: RouterAuditRecord) -> None: ...


def serialize_rejected(rejected: tuple[RejectedCandidate, ...]) -> list[dict[str, object]]:
    return [
        {"candidate_id": r.candidate_id, "reason_codes": list(r.reason_codes)} for r in rejected
    ]


def json_size_ok(value: object) -> bool:
    return len(json.dumps(value, allow_nan=False).encode("utf-8")) <= MAX_JSON_BYTES


def project_routed(
    routed: RoutedEdit,
    records: RoutingRecordPort,
    *,
    project_id: str,
    correlation_id: str,
    audit_id: UUID,
) -> RouterAuditRecord:
    decision = routed.decision
    body = routed.admission["decision"]
    if records.compute_decision_hash(body) != decision.decision_hash:
        raise ValueError("decision_hash does not cover the canonical decision payload")
    if body["operation"] != OPERATION or body["schema_version"] != SCHEMA_VERSION:
        raise ValueError("decision operation/schema_version differ from the router constants")
    selected = next(
        (
            c
            for c in routed.candidates
            if c.capability.capability_manifest_id == decision.selected_candidate
        ),
        None,
    )
    if selected is None or selected.registration is None:
        raise ValueError("effective candidate or its model manifest is missing")
    model_manifest_id = body["effective_model_manifest_id"]
    if selected.capability.model_manifest_id != model_manifest_id:
        raise ValueError("effective model manifest differs from the selected capability")
    capability = selected.capability
    return RouterAuditRecord(
        id=audit_id,
        tenant_id=decision.tenant_id,
        project_id=project_id,
        correlation_id=correlation_id,
        operation=OPERATION,
        schema_version=SCHEMA_VERSION,
        decision_hash=decision.decision_hash,
        outcome=OUTCOME_ROUTED,
        selected_candidate=decision.selected_candidate,
        effective_backend_id=decision.effective_backend_id,
        effective_model_manifest_id=model_manifest_id,
        model_version=selected.registration.revision,
        candidate_order=decision.candidate_order,
        rejected_candidates=decision.rejected_candidates,
        allow_fallback=decision.allow_fallback,
        maximum_fallbacks=decision.maximum_fallbacks,
        fallback_history=decision.fallback_history,
        fallback_reason_codes=decision.fallback_reason_codes,
        refusal_reason_codes=(),
        parameters={
            "stage": decision.stage,
            "prompt_bundle_id": routed.request.fallback_limit.prompt_bundle_id,
            "published_maximum_fallbacks": routed.request.fallback_limit.maximum_fallbacks,
            "backend_kind": capability.backend_id,
            "production_status": capability.production_status,
            "quality_profile": capability.quality_profile,
            "timeout_profile": capability.timeout_profile,
        },
    )


def project_refusal(
    refusal: RoutingRefusal,
    records: RoutingRecordPort,
    *,
    project_id: str,
    correlation_id: str,
    audit_id: UUID,
) -> RouterAuditRecord:
    body = {
        "tenant_id": refusal.tenant_id,
        "operation": refusal.operation,
        "reason_codes": list(refusal.reason_codes),
        "rejected_candidates": serialize_rejected(refusal.rejected_candidates),
    }
    if records.compute_decision_hash(body) != refusal.refusal_hash:
        raise ValueError("refusal_hash does not cover the canonical refusal payload")
    return RouterAuditRecord(
        id=audit_id,
        tenant_id=refusal.tenant_id,
        project_id=project_id,
        correlation_id=correlation_id,
        operation=refusal.operation,
        schema_version=SCHEMA_VERSION,
        decision_hash=refusal.refusal_hash,
        outcome=OUTCOME_REFUSED,
        selected_candidate=None,
        effective_backend_id=None,
        effective_model_manifest_id=None,
        model_version=None,
        candidate_order=(),
        rejected_candidates=refusal.rejected_candidates,
        allow_fallback=None,
        maximum_fallbacks=None,
        fallback_history=(),
        fallback_reason_codes=(),
        refusal_reason_codes=refusal.reason_codes,
        parameters={"stage": STAGE},
    )


class RouterAuditService:
    """Projects a router result and appends it through the sink; returns the stored record."""

    def __init__(
        self,
        sink: RouterAuditSink,
        records: RoutingRecordPort,
        *,
        new_id: Callable[[], UUID] = new_audit_id,
    ) -> None:
        self._sink = sink
        self._records = records
        self._new_id = new_id

    def record(
        self, result: RoutedEdit | RoutingRefusal, *, project_id: str, correlation_id: str
    ) -> RouterAuditRecord:
        audit_id = self._new_id()
        if isinstance(result, RoutedEdit):
            audit = project_routed(
                result,
                self._records,
                project_id=project_id,
                correlation_id=correlation_id,
                audit_id=audit_id,
            )
        else:
            audit = project_refusal(
                result,
                self._records,
                project_id=project_id,
                correlation_id=correlation_id,
                audit_id=audit_id,
            )
        for value in (serialize_rejected(audit.rejected_candidates), dict(audit.parameters)):
            if not json_size_ok(value):
                raise ValueError("audit JSON exceeds the 16 KB limit")
        self._sink.append(audit)
        return audit


__all__ = [
    "OUTCOME_REFUSED",
    "OUTCOME_ROUTED",
    "PARAMETER_ALLOWLIST",
    "RouterAuditRecord",
    "RouterAuditService",
    "RouterAuditSink",
    "StoredRouterAudit",
    "new_audit_id",
    "project_refusal",
    "project_routed",
    "serialize_rejected",
]
