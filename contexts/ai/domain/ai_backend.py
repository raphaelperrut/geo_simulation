"""AI Backend Contract domain: model-agnostic frozen values mirroring the five methods.

Payloads are opaque mappings validated by the shared public schemas; no backend,
model or planner type is imported. Planning is an internal stage mapped to
estimate/execute, never a sixth method. PlannerResult.v1 is referenced only by name.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

METHODS = ("supports", "estimate", "execute", "validate", "publish")
PLANNER_CONTRACT_REF = "PlannerResult.v1"
# Rejection/status reason code of validate()/execute(); not a schema type.
VISUAL_CONTEXT_REQUIRED = "VISUAL_CONTEXT_REQUIRED"

Payload = Mapping[str, Any]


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
    """Immutable descriptor projection with exactly the five method bindings."""

    backend_id: str
    adapter_version: str
    bindings: tuple[MethodBinding, ...]
    integrity: BackendIntegrity

    def __post_init__(self) -> None:
        if tuple(b.method for b in self.bindings) != METHODS:
            raise ValueError("exactly supports/estimate/execute/validate/publish required")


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


class AIBackend(Protocol):
    """Port implemented by adapters; signatures are independent of any model type."""

    def supports(self, request: BackendRequest) -> BackendResponse: ...

    def estimate(self, request: BackendRequest) -> BackendResponse: ...

    def execute(self, request: BackendRequest) -> BackendResponse: ...

    def validate(self, request: BackendRequest) -> BackendResponse: ...

    def publish(self, request: BackendRequest) -> BackendResponse: ...
