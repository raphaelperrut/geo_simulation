"""GEO-0801 segmentation service (Segmentation, application layer).

Single interface: patch + segmentation request -> Mask Artifact with lineage.
Sprint 1.9 is a normative exception to ADR-081: the only admitted backend is the
user-mask passthrough (the mask approved in GEO-0703), not a segmentation model.
SAM/SAMGeo stays for GEO-0801@2.3. No UI, HTTP, network or other-context imports.
"""

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

CAPABILITY = "mask.segment.v1"
BACKEND_ID = "SegmentationBackend"
USER_MASK_CAPABILITY_MANIFEST_ID = "segmentation-user-mask-v1"
USER_MASK_MODEL_MANIFEST_ID = "no-model-user-mask"
USER_MASK_MODEL_VERSION = "0"
ALLOWED_TENANTS = ("local", "dev-local")
MAX_MASK_SIDE = 4096


class SegmentationError(ValueError):
    """A segmentation invariant was violated."""


class InvalidSegmentationRequestError(SegmentationError):
    """The request is not a validated MaskPlan nor a user mask."""


class MaskPlanIsNotMaskArtifactError(SegmentationError):
    """A MaskPlan was offered where a Mask Artifact is required."""


class MaskDimensionMismatchError(SegmentationError):
    """Mask dimensions differ from the patch (or exceed the side limit)."""


class NonBinaryMaskError(SegmentationError):
    """Mask data holds values outside {0, 1}."""


class EmptyMaskError(SegmentationError):
    """The mask has no selected pixel."""


class TenantNotAllowedError(SegmentationError):
    """The tenant is outside the local/dev-local allowlist."""


class NoAdmittedBackendError(SegmentationError):
    """No backend is admitted for mask.segment.v1; carries candidates and reasons."""

    def __init__(self, evaluated: Sequence[tuple[str, str]]) -> None:
        self.evaluated = tuple(evaluated)
        detail = (
            "; ".join(f"{name}: {reason}" for name, reason in self.evaluated) or "no candidates"
        )
        super().__init__(f"no admitted backend for {CAPABILITY} ({detail})")


@dataclass(frozen=True, slots=True)
class PatchRef:
    """Patch identity: CRS, 6-coefficient affine and pixel size."""

    crs: str
    transform: tuple[float, float, float, float, float, float]
    width: int
    height: int

    def identity(self) -> bytes:
        return f"{self.crs}|{self.transform!r}|{self.width}x{self.height}".encode()


@dataclass(frozen=True, slots=True)
class MaskPlan:
    """Validated plan of a mask. Never a Mask Artifact."""

    plan_id: str


@dataclass(frozen=True, slots=True)
class UserMask:
    """Existing user mask (GEO-0703 output): binary 0/1, row-major."""

    width: int
    height: int
    data: bytes


@dataclass(frozen=True, slots=True)
class SegmentationRequest:
    tenant_id: str
    patch: PatchRef
    source: MaskPlan | UserMask


@dataclass(frozen=True, slots=True)
class MaskLineage:
    input_hash: str
    backend_id: str
    capability_manifest_id: str
    model_manifest_id: str
    model_version: str


@dataclass(frozen=True, slots=True)
class MaskArtifact:
    """Materialized mask with lineage. Distinct type from MaskPlan."""

    width: int
    height: int
    data: bytes
    lineage: MaskLineage


class SegmentationBackend(Protocol):
    """Local port: one method, no knowledge of the AI context."""

    capability_manifest_id: str
    model_manifest_id: str

    def admits(self, request: SegmentationRequest) -> str | None:
        """Return None when admitted, otherwise the refusal reason."""
        ...

    def materialize(self, request: SegmentationRequest) -> MaskArtifact: ...


class UserMaskBackend:
    """Deterministic passthrough of an existing mask; no model, no network."""

    capability_manifest_id = USER_MASK_CAPABILITY_MANIFEST_ID
    model_manifest_id = USER_MASK_MODEL_MANIFEST_ID

    def admits(self, request: SegmentationRequest) -> str | None:
        if isinstance(request.source, UserMask):
            return None
        return "request carries no user mask"

    def materialize(self, request: SegmentationRequest) -> MaskArtifact:
        source = request.source
        if isinstance(source, MaskPlan):
            raise MaskPlanIsNotMaskArtifactError("a MaskPlan is never a Mask Artifact")
        if not isinstance(source, UserMask):
            raise InvalidSegmentationRequestError("source must be a UserMask")
        patch = request.patch
        if not (0 < source.width <= MAX_MASK_SIDE and 0 < source.height <= MAX_MASK_SIDE):
            raise MaskDimensionMismatchError(f"mask side must be 1..{MAX_MASK_SIDE}")
        if (source.width, source.height) != (patch.width, patch.height):
            raise MaskDimensionMismatchError(
                f"mask {source.width}x{source.height} != patch {patch.width}x{patch.height}"
            )
        data = bytes(source.data)
        if len(data) != source.width * source.height:
            raise MaskDimensionMismatchError("mask data length does not match its dimensions")
        if data.translate(None, b"\x00\x01"):
            raise NonBinaryMaskError("mask values must be 0 or 1")
        if not any(data):
            raise EmptyMaskError("mask selects no pixel")
        digest = hashlib.sha256()
        digest.update(patch.identity())
        digest.update(b"\x00")
        digest.update(data)
        lineage = MaskLineage(
            input_hash=digest.hexdigest(),
            backend_id=BACKEND_ID,
            capability_manifest_id=self.capability_manifest_id,
            model_manifest_id=self.model_manifest_id,
            model_version=USER_MASK_MODEL_VERSION,
        )
        return MaskArtifact(source.width, source.height, data, lineage)


class SegmentationService:
    """Selects an admitted backend by candidates and materializes the Mask Artifact."""

    def __init__(self, candidates: Sequence[SegmentationBackend]) -> None:
        self._candidates = tuple(candidates)

    def segment(self, request: SegmentationRequest) -> MaskArtifact:
        if not isinstance(request, SegmentationRequest):
            raise InvalidSegmentationRequestError("request must be a SegmentationRequest")
        if request.tenant_id not in ALLOWED_TENANTS:
            raise TenantNotAllowedError(f"tenant {request.tenant_id!r} is not allowed")
        if not isinstance(request.source, (MaskPlan, UserMask)):
            raise InvalidSegmentationRequestError("source must be a MaskPlan or a UserMask")
        evaluated: list[tuple[str, str]] = []
        for backend in self._candidates:
            reason = backend.admits(request)
            if reason is None:
                artifact = backend.materialize(request)
                if not isinstance(artifact, MaskArtifact):
                    raise MaskPlanIsNotMaskArtifactError("backend returned a non Mask Artifact")
                return artifact
            evaluated.append((backend.capability_manifest_id, reason))
        raise NoAdmittedBackendError(evaluated)


def user_mask_capability_manifest() -> dict[str, object]:
    """Published capability record (capability-registry schema) for UserMaskBackend.

    Plain data: the AI context consumes it through the published contract, never by import.
    """
    return {
        "schema_version": "1.1.0",
        "capability_manifest_id": USER_MASK_CAPABILITY_MANIFEST_ID,
        "backend_id": BACKEND_ID,
        "model_manifest_id": USER_MASK_MODEL_MANIFEST_ID,
        "supported_operations": [CAPABILITY],
        "supported_modalities": ["RASTER", "MASK"],
        "supports_mask": True,
        "supports_scribble": False,
        "supports_reference_images": False,
        "maximum_pixels": MAX_MASK_SIDE * MAX_MASK_SIDE,
        "required_vram_mb": 0,
        "supported_dtypes": ["runtime-defined"],
        "license_status": "APPROVED",
        "production_status": "EXPERIMENTAL",
        "quality_profile": "user-mask-passthrough-v1",
        "timeout_profile": "local-deterministic",
        # EMPTY ON PURPOSE (owner decision, GEO-1203@1.9): the registry schema needs tenant ids
        # of >= 8 chars, so "local" is not publishable and the schema is not relaxed. This record
        # has no model and no network; tenant isolation comes from ALLOWED_TENANTS (local,
        # dev-local) enforced by SegmentationService and from the server-side authorization
        # (guard_edit + license attestation), never from the registry alone.
        "tenant_allowlist": [],
        "published_at": "2026-12-11T00:00:00Z",
    }
