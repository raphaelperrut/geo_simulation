"""AI Backend Contract domain: model-agnostic frozen values mirroring the five methods.

Payloads are opaque mappings validated by the shared public schemas; no backend,
model or planner type is imported. Planning is an internal stage mapped to
estimate/execute, never a sixth method. PlannerResult.v1 is referenced only by name.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from contexts.ai.domain.capability_registry import (
    BACKEND_BY_OPERATION,
    DATA_BACKEND_IDS,
    MODALITIES,
    STABLE_OPERATIONS,
)

METHODS = ("supports", "estimate", "execute", "validate", "publish")
PLANNER_CONTRACT_REF = "PlannerResult.v1"
# Rejection/status reason code of validate()/execute(); not a schema type.
VISUAL_CONTEXT_REQUIRED = "VISUAL_CONTEXT_REQUIRED"
REASON_CODES = (
    "UNSUPPORTED",
    "INVALID_REQUEST",
    "POLICY_DENIED",
    "RESOURCE_EXHAUSTED",
    "DEPENDENCY_UNAVAILABLE",
    "MODEL_LOAD_FAILED",
    "INFERENCE_FAILED",
    "OUTPUT_INVALID",
    "CANCELLED",
    "TIMED_OUT",
    "INTERNAL_ERROR",
    VISUAL_CONTEXT_REQUIRED,
)

Payload = Mapping[str, Any]
BackendKind = Literal["MODEL", "DATA"]


@dataclass(frozen=True)
class BackendContract:
    backend_kind: BackendKind
    supported_operations: tuple[str, ...]
    supported_modalities: tuple[str, ...]


_MODEL_MODALITIES = {
    "image.edit.v1": ("RASTER",),
    "mask.segment.v1": ("RASTER", "MASK"),
    "edit.intent.interpret.v1": ("TEXT", "STRUCTURED_CONTEXT"),
    "vector.vectorize.v1": ("RASTER", "VECTOR"),
}
BACKEND_CATALOG: Mapping[str, BackendContract] = {
    backend_id: BackendContract("MODEL", (operation,), _MODEL_MODALITIES[operation])
    for operation, backend_id in BACKEND_BY_OPERATION.items()
} | {backend_id: BackendContract("DATA", (), ("RASTER",)) for backend_id in DATA_BACKEND_IDS}


@dataclass(frozen=True)
class MethodBinding:
    """Side-effect, idempotency and timeout binding of one interface method."""

    method: str
    side_effects: str
    idempotency: str
    timeout_key: str

    def __post_init__(self) -> None:
        if self.method not in METHODS:
            raise ValueError("unsupported method")
        if not all((self.side_effects, self.idempotency, self.timeout_key)):
            raise ValueError("binding fields must not be blank")


@dataclass(frozen=True)
class BackendIntegrity:
    """Integrity data preserved verbatim from the descriptor."""

    descriptor_hash: str
    signature_required: bool
    signature_ref: str | None


@dataclass(frozen=True)
class AIBackendDescriptor:
    """Immutable descriptor projection for a model adapter or a data provider."""

    backend_id: str
    adapter_version: str
    bindings: tuple[MethodBinding, ...]
    integrity: BackendIntegrity
    backend_kind: BackendKind = "MODEL"
    supported_operations: tuple[str, ...] = ()
    supported_modalities: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.backend_kind not in ("MODEL", "DATA"):
            raise ValueError("unsupported backend_kind")
        methods = METHODS if self.backend_kind == "MODEL" else ()
        if tuple(binding.method for binding in self.bindings) != methods:
            raise ValueError("method bindings differ from backend_kind")
        if not set(self.supported_operations) <= set(STABLE_OPERATIONS):
            raise ValueError("unsupported operations")
        if not set(self.supported_modalities) <= set(MODALITIES):
            raise ValueError("unsupported modalities")
        catalog = BACKEND_CATALOG.get(self.backend_id)
        if catalog is None:
            if self.backend_kind == "DATA":
                raise ValueError("DATA backend_id must be registered in the catalog")
            return
        if self.backend_kind != catalog.backend_kind:
            raise ValueError("backend_kind differs from the catalog")
        if not set(catalog.supported_operations) <= set(self.supported_operations):
            raise ValueError("descriptor is missing the backend's catalog operation")
        if not set(catalog.supported_modalities) <= set(self.supported_modalities):
            raise ValueError("descriptor is missing the backend's catalog modalities")
        if self.backend_kind == "DATA" and self.supported_operations:
            raise ValueError("DATA backends cannot advertise model operations")


@dataclass(frozen=True)
class BackendRequest:
    """Opaque request envelope for any of the five methods."""

    method: str
    request_id: str
    tenant_id: str
    idempotency_key: str | None
    payload: Payload

    def __post_init__(self) -> None:
        if self.method not in METHODS:
            raise ValueError("unsupported method")
        if not self.tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        if self.method == "execute" and not (self.idempotency_key or "").strip():
            raise ValueError("execute requires idempotency_key")


@dataclass(frozen=True)
class BackendResponse:
    """Opaque response envelope; reason_code carries e.g. VISUAL_CONTEXT_REQUIRED."""

    method: str
    request_id: str
    status: str
    payload: Payload
    reason_code: str | None = None

    def __post_init__(self) -> None:
        if self.method not in METHODS:
            raise ValueError("unsupported method")
        if self.status not in {"OK", "FAILED"}:
            raise ValueError("unsupported status")
        if self.reason_code is not None and self.reason_code not in REASON_CODES:
            raise ValueError("unsupported reason_code")


class AIBackend(Protocol):
    """Port implemented by adapters; signatures are independent of any model type."""

    def supports(self, request: BackendRequest) -> BackendResponse: ...

    def estimate(self, request: BackendRequest) -> BackendResponse: ...

    def execute(self, request: BackendRequest) -> BackendResponse: ...

    def validate(self, request: BackendRequest) -> BackendResponse: ...

    def publish(self, request: BackendRequest) -> BackendResponse: ...
