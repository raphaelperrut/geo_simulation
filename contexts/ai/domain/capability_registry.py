"""Capability Registry domain: model-agnostic frozen values and filter semantics.

Identity of a capability is its operation; backend_id and model_manifest_id are
attributes. EXPERIMENTAL is publishable but excluded from productive routing by the
production_status filter. No storage, routing or database runtime lives here.
"""

from collections.abc import Iterable
from dataclasses import dataclass

STABLE_OPERATIONS = (
    "edit.intent.interpret.v1",
    "edit.plan.generate.v1",
    "mask.plan.generate.v1",
    "prompt.plan.generate.v1",
    "mask.segment.v1",
    "image.edit.v1",
    "vector.vectorize.v1",
)
BACKEND_BY_OPERATION = {
    "image.edit.v1": "ImageEditBackend",
    "mask.segment.v1": "SegmentationBackend",
    "edit.intent.interpret.v1": "AnalysisBackend",
    "vector.vectorize.v1": "VectorizationBackend",
}
DATA_BACKEND_IDS = ("RasterRepository", "TileProvider")
MODALITIES = (
    "TEXT",
    "MASK",
    "SCRIBBLE",
    "REFERENCE_IMAGE",
    "RASTER",
    "VECTOR",
    "STRUCTURED_CONTEXT",
)
LICENSE_STATUSES = ("APPROVED", "RESTRICTED", "BLOCKED", "UNKNOWN")
PRODUCTION_STATUSES = ("EXPERIMENTAL", "CANARY", "PRODUCTION", "DEPRECATED", "BLOCKED")
# Statuses a productive routing query may list; EXPERIMENTAL stays publishable only.
PRODUCTIVE_STATUSES = ("CANARY", "PRODUCTION")
EXCLUSION_REASONS = (
    "OPERATION",
    "LICENSE_STATUS",
    "PRODUCTION_STATUS",
    "REQUIRED_VRAM_MB",
    "MAXIMUM_PIXELS",
    "SUPPORTED_MODALITIES",
    "TENANT_ALLOWLIST",
)


def _all_in(values: Iterable[str], allowed: tuple[str, ...], label: str) -> None:
    unknown = [v for v in values if v not in allowed]
    if unknown:
        raise ValueError(f"unsupported {label}: {unknown}")


@dataclass(frozen=True)
class Capability:
    """Immutable projection of one published model capability."""

    capability_manifest_id: str
    backend_id: str
    model_manifest_id: str
    supported_operations: tuple[str, ...]
    supported_modalities: tuple[str, ...]
    supports_mask: bool
    supports_scribble: bool
    supports_reference_images: bool
    maximum_pixels: int
    required_vram_mb: int
    supported_dtypes: tuple[str, ...]
    license_status: str
    production_status: str
    quality_profile: str
    timeout_profile: str
    published_at: str
    tenant_allowlist: tuple[str, ...] = ()
    cost_profile: str | None = None

    def __post_init__(self) -> None:
        if not self.supported_operations or not self.supported_modalities:
            raise ValueError("operations and modalities must not be empty")
        _all_in(self.supported_operations, STABLE_OPERATIONS, "operation")
        _all_in(self.supported_modalities, MODALITIES, "modality")
        if self.backend_id in DATA_BACKEND_IDS:
            raise ValueError("DATA backends cannot publish model capabilities")
        if any(
            operation not in self.supported_operations
            for operation, backend_id in BACKEND_BY_OPERATION.items()
            if backend_id == self.backend_id
        ):
            raise ValueError("capability is missing the backend's catalog operation")
        _all_in((self.license_status,), LICENSE_STATUSES, "license_status")
        _all_in((self.production_status,), PRODUCTION_STATUSES, "production_status")
        if self.maximum_pixels < 1 or self.required_vram_mb < 0:
            raise ValueError("maximum_pixels >= 1 and required_vram_mb >= 0 required")

    @property
    def operations(self) -> tuple[str, ...]:
        """Stable identities of this capability (operation names, never model names)."""
        return self.supported_operations


@dataclass(frozen=True)
class CapabilityQuery:
    """First-class filter parameters applied before routing decisions."""

    operation: str
    tenant_id: str
    license_status: tuple[str, ...]
    production_status: tuple[str, ...]
    required_vram_mb: int  # VRAM budget available
    maximum_pixels: int  # pixel count needed
    supported_modalities: tuple[str, ...]  # modalities needed

    def __post_init__(self) -> None:
        _all_in((self.operation,), STABLE_OPERATIONS, "operation")
        if not self.tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        _all_in(self.license_status, LICENSE_STATUSES, "license_status")
        _all_in(self.production_status, PRODUCTION_STATUSES, "production_status")
        _all_in(self.supported_modalities, MODALITIES, "modality")


@dataclass(frozen=True)
class FilterResult:
    selected: tuple[str, ...]
    excluded: tuple[tuple[str, tuple[str, ...]], ...]


def exclusion_reasons(capability: Capability, query: CapabilityQuery) -> tuple[str, ...]:
    """Reasons (in EXCLUSION_REASONS order) why the capability is filtered out."""
    failed = {
        "OPERATION": query.operation not in capability.supported_operations,
        "LICENSE_STATUS": capability.license_status not in query.license_status,
        "PRODUCTION_STATUS": capability.production_status not in query.production_status
        or capability.production_status not in PRODUCTIVE_STATUSES,
        "REQUIRED_VRAM_MB": capability.required_vram_mb > query.required_vram_mb,
        "MAXIMUM_PIXELS": capability.maximum_pixels < query.maximum_pixels,
        "SUPPORTED_MODALITIES": not set(query.supported_modalities)
        <= set(capability.supported_modalities),
        "TENANT_ALLOWLIST": bool(capability.tenant_allowlist)
        and query.tenant_id not in capability.tenant_allowlist,
    }
    return tuple(reason for reason in EXCLUSION_REASONS if failed[reason])


def filter_capabilities(capabilities: Iterable[Capability], query: CapabilityQuery) -> FilterResult:
    selected: list[str] = []
    excluded: list[tuple[str, tuple[str, ...]]] = []
    for capability in capabilities:
        reasons = exclusion_reasons(capability, query)
        if reasons:
            excluded.append((capability.capability_manifest_id, reasons))
        else:
            selected.append(capability.capability_manifest_id)
    return FilterResult(tuple(selected), tuple(excluded))


def modalities_within_runtime(capability: Capability, runtime: Iterable[str]) -> bool:
    """ADR-081: published modalities never exceed the runtime modalities."""
    return set(capability.supported_modalities) <= set(runtime)
