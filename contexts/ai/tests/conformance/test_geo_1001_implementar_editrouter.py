from dataclasses import replace

import pytest

from contexts.ai.adapters.routing import check_stage, compute_decision_hash, decision_from_record
from contexts.ai.application.geo_1001_implementar_editrouter import (
    ELIMINATION_ORDER,
    EditCandidate,
    EditRoutingRequest,
    RoutedEdit,
    RoutingRecordPort,
    RoutingRefusal,
    candidate_reasons,
    fall_back,
    route,
)
from contexts.ai.application.geo_1007_model_manager import ModelRegistration
from contexts.ai.domain.capability_registry import Capability, CapabilityQuery
from contexts.ai.domain.routing import EDITOR_PRECONDITIONS, FallbackLimit, RoutingDecision

pytestmark = pytest.mark.ai_conformance

TENANT = "tenant-0001"
HASH = "a" * 64


def _cap(cid: str, backend: str = "ImageEditBackend", status: str = "PRODUCTION") -> Capability:
    return Capability(
        capability_manifest_id=cid,
        backend_id=backend,
        model_manifest_id=f"model-{cid}",
        supported_operations=("image.edit.v1",),
        supported_modalities=("TEXT", "MASK", "RASTER"),
        supports_mask=True,
        supports_scribble=False,
        supports_reference_images=False,
        maximum_pixels=4_000_000,
        required_vram_mb=8000,
        supported_dtypes=("bf16",),
        license_status="APPROVED",
        production_status=status,
        quality_profile="standard",
        timeout_profile="default",
        published_at="2026-12-11T00:00:00Z",
    )


def _reg(eligible: bool = True, checkpoint: str | None = HASH) -> ModelRegistration:
    return ModelRegistration(
        tenant_id=TENANT,
        model_id="Qwen/Qwen-Image-Edit-2511",
        schema_version="2.0.0",
        revision="rev",
        provider="Qwen",
        upstream_repository="https://huggingface.co/Qwen/Qwen-Image-Edit-2511",
        runtime_revision="rt",
        created_at="2026-12-11T00:00:00Z",
        checkpoint_hash=checkpoint,
        execution_eligible=eligible,
        allow_alternative=False,
    )


def _cand(cid: str, backend: str = "ImageEditBackend", status: str = "PRODUCTION") -> EditCandidate:
    return EditCandidate(_cap(cid, backend, status), _reg(), True)


def _request(max_fallbacks: int = 2, allow: bool = True, **over: object) -> EditRoutingRequest:
    base = EditRoutingRequest(
        tenant_id=TENANT,
        query=CapabilityQuery(
            operation="image.edit.v1",
            tenant_id=TENANT,
            license_status=("APPROVED",),
            production_status=("CANARY", "PRODUCTION"),
            required_vram_mb=16000,
            maximum_pixels=1_000_000,
            supported_modalities=("TEXT", "MASK"),
        ),
        fallback_limit=FallbackLimit("bundle-0001", max_fallbacks),
        allow_fallback=allow,
        editor_preconditions=dict.fromkeys(EDITOR_PRECONDITIONS, True),
        allowed_quality_profiles=("standard",),
        records=RoutingRecordPort(compute_decision_hash, decision_from_record, check_stage),
    )
    return replace(base, **over)  # type: ignore[arg-type]


POOL = [
    _cand("cap-b0000002", "BackendB"),
    _cand("cap-a0000001", "BackendA", "CANARY"),
    _cand("cap-c0000003", "BackendA"),
]


def _routed(result: object) -> RoutedEdit:
    assert isinstance(result, RoutedEdit)
    return result


def test_documented_elimination_order() -> None:
    assert ELIMINATION_ORDER == (
        "CAPABILITY",
        "MODEL_MANIFEST",
        "PROVIDER_POLICY",
        "QUALITY_PROFILE",
    )


def test_deterministic_order_and_hash() -> None:
    first = _routed(route(_request(), POOL))
    second = _routed(route(_request(), list(reversed(POOL))))
    assert first.decision == second.decision
    # production before canary; then backend_id asc; then capability id asc
    assert first.decision.candidate_order == ("cap-c0000003", "cap-b0000002", "cap-a0000001")
    assert first.decision.selected_candidate == "cap-c0000003"
    body = first.admission["decision"]
    assert len(first.decision.decision_hash) == 64
    assert compute_decision_hash(body) == first.decision.decision_hash
    assert decision_from_record("editor", first.admission) == first.decision


def test_invariants() -> None:
    d = _routed(route(_request(), POOL)).decision
    assert d.selected_candidate and d.selected_candidate in d.candidate_order
    with pytest.raises(ValueError):
        replace(d, selected_candidate="other-0000")


def test_qwen_ineligible_is_refused_with_reasons() -> None:
    qwen = EditCandidate(_cap("cap-qwen0001", status="EXPERIMENTAL"), _reg(False, None), True)
    result = route(_request(), [qwen])
    assert isinstance(result, RoutingRefusal)
    assert not isinstance(result, RoutingDecision)
    assert result.reason_codes == ("NO_ELIGIBLE_CANDIDATE",)
    codes = result.rejected_candidates[0].reason_codes
    assert {
        "CAPABILITY_PRODUCTION_STATUS",
        "MANIFEST_EXECUTION_INELIGIBLE",
        "PENDING_CHECKPOINT_PIN",
    } <= set(codes)


def test_experimental_never_selected_while_production_kept() -> None:
    qwen = EditCandidate(_cap("cap-qwen0001", status="EXPERIMENTAL"), _reg(False, None), True)
    routed = _routed(route(_request(), [qwen, *POOL]))
    assert "cap-qwen0001" not in routed.decision.candidate_order
    assert routed.decision.rejected_candidates[0].candidate_id == "cap-qwen0001"
    assert routed.decision.selected_candidate == "cap-c0000003"


@pytest.mark.parametrize(
    ("candidate", "expected"),
    [
        (EditCandidate(_cap("cap-x0000001"), None, True), "MODEL_MANIFEST_MISSING"),
        (EditCandidate(_cap("cap-x0000001"), _reg(False), True), "MANIFEST_EXECUTION_INELIGIBLE"),
        (EditCandidate(_cap("cap-x0000001"), _reg(True, None), True), "PENDING_CHECKPOINT_PIN"),
        (EditCandidate(_cap("cap-x0000001"), _reg(), False), "PROVIDER_POLICY_INVALID"),
        (
            replace(
                _cand("cap-x0000001"),
                capability=replace(_cap("cap-x0000001"), quality_profile="draft"),
            ),
            "QUALITY_PROFILE_NOT_ALLOWED",
        ),
        (
            replace(
                _cand("cap-x0000001"),
                capability=replace(_cap("cap-x0000001"), license_status="BLOCKED"),
            ),
            "CAPABILITY_LICENSE_STATUS",
        ),
        (
            replace(
                _cand("cap-x0000001"),
                capability=replace(_cap("cap-x0000001"), required_vram_mb=99999),
            ),
            "CAPABILITY_REQUIRED_VRAM_MB",
        ),
        (
            replace(
                _cand("cap-x0000001"), capability=replace(_cap("cap-x0000001"), maximum_pixels=10)
            ),
            "CAPABILITY_MAXIMUM_PIXELS",
        ),
        (
            replace(
                _cand("cap-x0000001"),
                capability=replace(_cap("cap-x0000001"), tenant_allowlist=("other-tenant",)),
            ),
            "CAPABILITY_TENANT_ALLOWLIST",
        ),
        (
            replace(
                _cand("cap-x0000001"),
                capability=replace(_cap("cap-x0000001"), supported_modalities=("TEXT",)),
            ),
            "CAPABILITY_SUPPORTED_MODALITIES",
        ),
    ],
)
def test_reason_per_category(candidate: EditCandidate, expected: str) -> None:
    assert expected in candidate_reasons(candidate, _request())


@pytest.mark.parametrize("flag", EDITOR_PRECONDITIONS)
def test_editor_eligible_per_flag(flag: str) -> None:
    pre = dict.fromkeys(EDITOR_PRECONDITIONS, True)
    pre[flag] = False
    result = route(_request(editor_preconditions=pre), POOL)
    assert isinstance(result, RoutingRefusal)
    assert result.reason_codes == ("EDITOR_PRECONDITIONS_NOT_MET",)


def test_other_operation_refused() -> None:
    query = replace(_request().query, operation="mask.segment.v1")
    result = route(_request(query=query), POOL)
    assert isinstance(result, RoutingRefusal)
    assert result.reason_codes == ("OPERATION_NOT_SUPPORTED",)


def test_explicit_bounded_fallback() -> None:
    first = _routed(route(_request(2), POOL))
    second = _routed(fall_back(first, "BACKEND_TIMEOUT"))
    assert second.decision.backend_changed_by_fallback
    assert second.decision.selected_candidate == "cap-b0000002"
    assert second.decision.fallback_history == ("cap-b0000002",)
    assert second.decision.fallback_reason_codes == ("BACKEND_TIMEOUT",)
    assert second.decision.decision_hash != first.decision.decision_hash
    third = _routed(fall_back(second, "BACKEND_ERROR"))
    assert third.decision.fallback_history == ("cap-b0000002", "cap-a0000001")
    exhausted = fall_back(third, "BACKEND_ERROR")
    assert isinstance(exhausted, RoutingRefusal)
    assert exhausted.reason_codes == ("FALLBACK_LIMIT_REACHED",)


@pytest.mark.parametrize("limit", [0, 3])
def test_fallback_limit_boundaries(limit: int) -> None:
    routed = _routed(route(_request(limit), POOL))
    assert routed.decision.maximum_fallbacks == limit
    result = fall_back(routed, "BACKEND_TIMEOUT")
    if limit == 0:
        assert isinstance(result, RoutingRefusal)
        assert result.reason_codes == ("FALLBACK_LIMIT_REACHED",)
    else:
        assert isinstance(result, RoutedEdit)
    with pytest.raises(ValueError):
        FallbackLimit("bundle-0001", 4)


def test_fallback_not_allowed() -> None:
    routed = _routed(route(_request(2, allow=False), POOL))
    result = fall_back(routed, "BACKEND_TIMEOUT")
    assert isinstance(result, RoutingRefusal)
    assert result.reason_codes == ("FALLBACK_NOT_ALLOWED",)


def test_experimental_does_not_replace_production() -> None:
    # EXPERIMENTAL only reaches the order if the query allowed it; fallback must still skip it.
    pool = [
        _cand("cap-p0000001"),
        _cand("cap-e0000002", "BackendE", "EXPERIMENTAL"),
    ]
    routed = _routed(route(_request(), pool))
    assert routed.decision.candidate_order == ("cap-p0000001",)
    result = fall_back(routed, "BACKEND_ERROR")
    assert isinstance(result, RoutingRefusal)
    assert result.reason_codes == ("NO_FALLBACK_CANDIDATE",)


def test_refusal_hash_is_deterministic() -> None:
    assert route(_request(), []) == route(_request(), [])
