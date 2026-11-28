"""Reference-only AIBackend Protocol for Contract v2.1.

This module defines the language-level shape expected from adapters. It is not a
production implementation and deliberately depends only on the Python standard
library. Canonical wire contracts remain the JSON Schema and normative Markdown.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal, Protocol, TypedDict, runtime_checkable

JsonObject = Mapping[str, Any]


class BackendDescriptor(TypedDict):
    """Catalog fields of a v2.1 descriptor; the full record uses the JSON Schema.

    MODEL descriptors bind all five methods. DATA descriptors expose Geo metadata
    through published Geo contracts and have empty interface_methods and method_contracts.
    """

    backend_id: str
    adapter_version: str
    backend_kind: Literal["MODEL", "DATA"]
    supported_operations: Sequence[str]
    supported_modalities: Sequence[str]
    interface_methods: Sequence[str]
    method_contracts: Mapping[str, JsonObject]


@dataclass(frozen=True, slots=True)
class BackendCallContext:
    """Tenant scope and opaque references are resolved and authorized server-side."""

    request_id: str
    correlation_id: str
    tenant_id: str
    backend_id: str
    adapter_version: str
    deadline: datetime
    idempotency_key: str | None = None
    cancellation_token_ref: str | None = None


@dataclass(frozen=True, slots=True)
class SupportsRequest:
    context: BackendCallContext
    operation: str
    required_capabilities: Sequence[str]
    prompt_bundle_summary: JsonObject
    input_metadata: Sequence[JsonObject]
    constraints: JsonObject


@dataclass(frozen=True, slots=True)
class SupportsResult:
    supported: bool
    reason_codes: Sequence[str]
    matched_capabilities: Sequence[str]
    required_preprocessing: Sequence[JsonObject]
    unsupported_constraints: Sequence[str]
    descriptor_fingerprint: str


@dataclass(frozen=True, slots=True)
class EstimateRequest:
    context: BackendCallContext
    execution_candidate: JsonObject
    budget: JsonObject
    telemetry_snapshot: JsonObject


@dataclass(frozen=True, slots=True)
class EstimateResult:
    eligible: bool
    estimates: JsonObject
    admission_recommendation: str
    confidence: float
    estimation_model_version: str
    expires_at: datetime
    reason_codes: Sequence[str]


@dataclass(frozen=True, slots=True)
class ExecuteRequest:
    context: BackendCallContext
    prompt_bundle: JsonObject
    execution_plan: JsonObject
    artifact_refs: Sequence[JsonObject]
    workspace_ref: str
    attempt_number: int

    def __post_init__(self) -> None:
        if not (self.context.idempotency_key or "").strip():
            raise ValueError("execute requires idempotency_key")


@dataclass(frozen=True, slots=True)
class ExecuteResult:
    execution_status: str
    staged_outputs: Sequence[JsonObject]
    effective_parameters: JsonObject
    usage_metrics: JsonObject
    model_manifest_id: str
    reproducibility_fingerprint: str
    diagnostic_artifact_ids: Sequence[str]
    completion_disposition: str


@dataclass(frozen=True, slots=True)
class ValidateRequest:
    context: BackendCallContext
    prompt_bundle: JsonObject
    execution_plan: JsonObject
    staged_outputs: Sequence[JsonObject]
    quality_checks: Sequence[JsonObject]


@dataclass(frozen=True, slots=True)
class ValidateResult:
    valid: bool
    check_results: Sequence[JsonObject]
    blocking_failures: Sequence[JsonObject]
    warnings: Sequence[JsonObject]
    recommended_disposition: str
    validation_report_artifact_id: str | None


@dataclass(frozen=True, slots=True)
class PublishRequest:
    context: BackendCallContext
    validation_result: ValidateResult
    staged_outputs: Sequence[JsonObject]
    output_profile: JsonObject
    lineage: Sequence[JsonObject]
    compare_and_set_token: str


@dataclass(frozen=True, slots=True)
class PublishResult:
    published: bool
    artifact_ids: Sequence[str]
    publication_manifest_artifact_id: str
    superseded_artifact_ids: Sequence[str]
    audit_event_id: str


@runtime_checkable
class AIBackend(Protocol):
    """Every MODEL adapter implements exactly these public operations."""

    async def supports(self, request: SupportsRequest) -> SupportsResult:
        """Return capability compatibility without side effects."""
        ...

    async def estimate(self, request: EstimateRequest) -> EstimateResult:
        """Estimate resources, latency and admission eligibility."""
        ...

    async def execute(self, request: ExecuteRequest) -> ExecuteResult:
        """Execute the immutable plan and create staged outputs only."""
        ...

    async def validate(self, request: ValidateRequest) -> ValidateResult:
        """Validate staged outputs against technical and quality contracts."""
        ...

    async def publish(self, request: PublishRequest) -> PublishResult:
        """Idempotently promote validated outputs through the Artifact port."""
        ...
