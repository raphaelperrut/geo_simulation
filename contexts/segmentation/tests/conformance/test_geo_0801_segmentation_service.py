"""GEO-0801@1.9 conformance: SegmentationService + UserMaskBackend (synthetic data only)."""

import hashlib

import pytest

from contexts.segmentation.application.geo_0801_segmentation_service import (
    BACKEND_ID,
    EmptyMaskError,
    InvalidSegmentationRequestError,
    MaskArtifact,
    MaskDimensionMismatchError,
    MaskPlan,
    MaskPlanIsNotMaskArtifactError,
    NoAdmittedBackendError,
    NonBinaryMaskError,
    PatchRef,
    SegmentationRequest,
    SegmentationService,
    TenantNotAllowedError,
    UserMask,
    UserMaskBackend,
    user_mask_capability_manifest,
)

pytestmark = pytest.mark.unit
PATCH = PatchRef("EPSG:3857", (10.0, 0.0, 100.0, 0.0, -10.0, 200.0), 4, 3)
DATA = bytes([0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0])


def request(source: object, tenant: str = "local", patch: PatchRef = PATCH) -> SegmentationRequest:
    return SegmentationRequest(tenant, patch, source)  # type: ignore[arg-type]


def service() -> SegmentationService:
    return SegmentationService([UserMaskBackend()])


def test_user_mask_becomes_mask_artifact_with_real_lineage() -> None:
    artifact = service().segment(request(UserMask(4, 3, DATA), "dev-local"))
    assert type(artifact) is MaskArtifact and artifact.data == DATA
    expected = hashlib.sha256(PATCH.identity() + b"\x00" + DATA).hexdigest()
    lineage = artifact.lineage
    assert lineage.input_hash == expected
    assert (lineage.backend_id, lineage.model_version) == (BACKEND_ID, "0")
    assert lineage.model_manifest_id == "no-model-user-mask"


def test_deterministic_and_input_sensitive() -> None:
    first = service().segment(request(UserMask(4, 3, DATA)))
    assert first == service().segment(request(UserMask(4, 3, DATA)))
    other = service().segment(request(UserMask(4, 3, DATA[:-1] + b"\x01")))
    assert other.lineage.input_hash != first.lineage.input_hash


def test_mask_plan_is_never_a_mask_artifact() -> None:
    assert not issubclass(MaskPlan, MaskArtifact) and not issubclass(MaskArtifact, MaskPlan)
    with pytest.raises(MaskPlanIsNotMaskArtifactError):
        UserMaskBackend().materialize(request(MaskPlan("plan_1")))
    with pytest.raises(NoAdmittedBackendError) as info:
        service().segment(request(MaskPlan("plan_1")))
    assert info.value.evaluated == (("segmentation-user-mask-v1", "request carries no user mask"),)


def test_empty_mask_is_explicit_domain_error() -> None:
    with pytest.raises(EmptyMaskError):
        service().segment(request(UserMask(4, 3, bytes(12))))


@pytest.mark.parametrize(
    "mask",
    [UserMask(5, 3, bytes([1]) * 15), UserMask(4, 2, bytes([1]) * 8), UserMask(4, 3, DATA[:-1])],
)
def test_dimension_mismatch(mask: UserMask) -> None:
    with pytest.raises(MaskDimensionMismatchError):
        service().segment(request(mask))


def test_side_above_4096_rejected() -> None:
    patch = PatchRef("EPSG:3857", PATCH.transform, 4097, 1)
    with pytest.raises(MaskDimensionMismatchError):
        service().segment(request(UserMask(4097, 1, bytes([1]) * 4097), patch=patch))


def test_non_binary_rejected() -> None:
    with pytest.raises(NonBinaryMaskError):
        service().segment(request(UserMask(4, 3, DATA[:-1] + b"\x02")))


def test_tenant_outside_allowlist_rejected() -> None:
    with pytest.raises(TenantNotAllowedError):
        service().segment(request(UserMask(4, 3, DATA), "tenant-x"))


def test_no_candidates_is_typed_refusal() -> None:
    with pytest.raises(NoAdmittedBackendError) as info:
        SegmentationService([]).segment(request(UserMask(4, 3, DATA)))
    assert info.value.evaluated == ()


def test_invalid_request_and_source_rejected() -> None:
    with pytest.raises(InvalidSegmentationRequestError):
        service().segment(request("not-a-source"))
    with pytest.raises(InvalidSegmentationRequestError):
        service().segment(None)  # type: ignore[arg-type]


def test_manifest_is_sentinel_experimental_and_no_sam() -> None:
    manifest = user_mask_capability_manifest()
    assert manifest["model_manifest_id"] == "no-model-user-mask"
    assert manifest["backend_id"] == "SegmentationBackend"
    assert manifest["production_status"] == "EXPERIMENTAL"
    assert manifest["tenant_allowlist"] == []  # intentional: see the service comment
    assert manifest["supported_operations"] == ["mask.segment.v1"]
    assert "sam" not in str(manifest).lower()
