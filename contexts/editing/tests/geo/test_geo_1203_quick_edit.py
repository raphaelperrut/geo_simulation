"""GEO-1203@1.9 (6a) Editing use case: variations, overlay, rollback, tenant, typed errors.

Stages are local fakes (the ports are structural); no AI adapter, no other context.
"""

import json
from pathlib import Path
from typing import Any

import pytest

from contexts.editing.application.edit_job_service import EditJobService
from contexts.editing.application.geo_1203_quick_edit import (
    DISCARDED,
    SESSION_APPLIED,
    SESSION_AWAITING_CHOICE,
    SESSION_ROLLED_BACK,
    BaseImage,
    BaseIntegrityError,
    CompiledPrompt,
    CrossTenantInputError,
    EditBackendError,
    EditFailure,
    EditRefusal,
    EditRefusedError,
    EditResult,
    InvalidQuickEditRequestError,
    InvalidSessionStateError,
    LicenseDecision,
    LicenseDeniedError,
    MaskResult,
    OverlayViolationError,
    QuickEditRequest,
    QuickEditService,
    QuickEditSession,
    ReservedIdRejectedError,
    SessionEntry,
    SessionNotFoundError,
    TenantNotAllowedError,
    UserMaskInput,
    VariationIndexOutOfRangeError,
    parse_quick_edit_payload,
    session_key,
)

FIXTURE = json.loads(
    (Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-1203/manifest.json").read_text()
)
W, H = FIXTURE["width"], FIXTURE["height"]
MASK = bytes(
    1 if [x, y] in FIXTURE["mask_selected_pixels"] else 0 for y in range(H) for x in range(W)
)
BASE_DATA = bytes(range(3 * W * H))


class Planner:
    def plan(self, request_id: str, instruction: str) -> dict[str, Any]:
        return {"planner_result_id": "planres_x"}


class Gate:
    def __init__(self, allowed: bool = True) -> None:
        self.allowed, self.calls = allowed, 0

    def authorize(self, request: QuickEditRequest) -> LicenseDecision:
        self.calls += 1
        return (
            LicenseDecision(self.allowed, "v2", "att-1") if self.allowed else LicenseDecision(False)
        )


class Masks:
    def materialize(self, request: QuickEditRequest) -> MaskResult:
        return MaskResult(
            W,
            H,
            request.mask.data,
            "in-hash",
            "SegmentationBackend",
            "cap",
            "no-model-user-mask",
            "1",
        )


class Prompts:
    def compile(
        self, request: Any, planner: Any, mask: Any, lic: Any, seed: int, index: int
    ) -> CompiledPrompt:
        return CompiledPrompt({"seed": seed}, f"hash-{seed}")


class Editor:
    def __init__(self, outcome: str = "OK") -> None:
        self.outcome = outcome
        self.seeds: list[int] = []

    def edit(
        self, request: Any, mask: Any, compiled: Any, lic: Any, seed: int, planner: Any
    ) -> Any:
        self.seeds.append(seed)
        if self.outcome == "REFUSED":
            return EditRefusal(("MANIFEST_EXECUTION_INELIGIBLE",), "rh", "audit-1")
        if self.outcome == "FAILED":
            return EditFailure("BACKEND_FAILED")
        data = bytearray(request.base.data)
        for i, sel in enumerate(mask.data):
            if sel:
                data[3 * i : 3 * i + 3] = bytes([seed % 251] * 3)
        if self.outcome == "OUTSIDE":
            data[0] ^= 0xFF
        return EditResult(
            bytes(data), "ImageEditBackend", "rev-test", "dh", "audit-1", {}, "plan-hash"
        )


def request(**over: Any) -> QuickEditRequest:
    tenant = over.pop("tenant_id", "local")
    base = BaseImage(
        "base-1", tenant, "proj-1", W, H, BASE_DATA, "EPSG:31983", (1.0, 0, 0, 0, -1.0, 0)
    )
    values: dict[str, Any] = dict(
        request_id="req-1",
        tenant_id=tenant,
        organization_id="org-1",
        project_id="proj-1",
        principal_id="p-1",
        source_id="src-1",
        instruction=FIXTURE["instruction"],
        base=base,
        mask=UserMaskInput("mask-1", tenant, "base-1", W, H, MASK),
    )
    values.update(over)
    return QuickEditRequest(**values)


class InMemorySessionStore:
    def __init__(self) -> None:
        self.entries: dict[tuple[str, str, str], SessionEntry] = {}

    def get(self, tenant_id: str, principal_id: str, session_id: str) -> SessionEntry | None:
        return self.entries.get((tenant_id, principal_id, session_id))

    def create(self, entry: SessionEntry) -> None:
        self.entries[session_key(entry)] = entry

    def replace(self, previous: SessionEntry, updated: SessionEntry) -> bool:
        if self.entries.get(session_key(previous)) != previous:
            return False
        self.entries[session_key(updated)] = updated
        return True


def service(editor: Editor | None = None, gate: Gate | None = None, **kw: Any) -> QuickEditService:
    ids = iter(f"id-{i}" for i in range(1000))
    return QuickEditService(
        planner=Planner(), license_gate=gate or Gate(), masks=Masks(), prompts=Prompts(),
        editor=editor or Editor(), store=InMemorySessionStore(), new_id=lambda: next(ids), **kw,
    )  # fmt: skip


def test_default_one_variation_nothing_applied_until_choice() -> None:
    svc = service()
    session = svc.submit(request())
    assert len(session.variations) == 1 and session.state == SESSION_AWAITING_CHOICE
    assert session.overlay is None
    assert svc.effective_image(session.session_id, "local", "p-1") == BASE_DATA


@pytest.mark.parametrize("tenant", FIXTURE["tenants"])
def test_allowed_tenants(tenant: str) -> None:
    assert service().submit(request(tenant_id=tenant)).tenant_id == tenant


def test_other_tenant_and_cross_tenant_inputs_denied() -> None:
    with pytest.raises(TenantNotAllowedError):
        service().submit(request(tenant_id="other-tenant"))
    foreign = BaseImage("base-1", "dev-local", "proj-1", W, H, BASE_DATA, "c", (0,) * 6)
    with pytest.raises(CrossTenantInputError):
        service().submit(request(base=foreign))
    foreign_mask = UserMaskInput("m", "dev-local", "base-1", W, H, MASK)
    with pytest.raises(CrossTenantInputError):
        service().submit(request(mask=foreign_mask))
    other_base_mask = UserMaskInput("m", "local", "base-2", W, H, MASK)
    with pytest.raises(CrossTenantInputError):
        service().submit(request(mask=other_base_mask))


def test_variations_distinct_seed_own_lineage_and_discard() -> None:
    editor = Editor()
    svc = service(editor)
    session = svc.submit(request(variations=3))
    seeds = [v.lineage.seed for v in session.variations]
    assert len(set(seeds)) == 3 and editor.seeds == seeds
    assert len({v.lineage.lineage_id for v in session.variations}) == 3
    assert all(v.lineage.prompt_bundle_hash == f"hash-{v.lineage.seed}" for v in session.variations)
    assert all(v.lineage.backend_id and v.lineage.model_version for v in session.variations)
    chosen = svc.choose(session.session_id, "local", "p-1", 1)
    assert chosen.state == SESSION_APPLIED and chosen.overlay is not None
    assert chosen.overlay.lineage.seed == seeds[1]
    assert [v.lineage.state for v in chosen.variations] == [DISCARDED, "CHOSEN", DISCARDED]
    assert chosen.variations[0].image is None and chosen.variations[2].image is None
    with pytest.raises(InvalidSessionStateError):
        svc.choose(session.session_id, "local", "p-1", 0)


@pytest.mark.parametrize("n", [0, 4, True, "1"])
def test_variation_count_bounds(n: Any) -> None:
    with pytest.raises(InvalidQuickEditRequestError):
        service().submit(request(variations=n))


def test_max_variations_is_configurable_but_capped() -> None:
    with pytest.raises(InvalidQuickEditRequestError):
        service(max_variations=2).submit(request(variations=3))
    with pytest.raises(ValueError):
        service(max_variations=4)


@pytest.mark.parametrize("index", [-1, 1, 99, True, "0"])
def test_choice_index_out_of_range_is_typed(index: Any) -> None:
    svc = service()
    session = svc.submit(request())
    with pytest.raises(VariationIndexOutOfRangeError):
        svc.choose(session.session_id, "local", "p-1", index)


@pytest.mark.parametrize("tenant", FIXTURE["tenants"])
def test_variation_image_is_owner_scoped_and_ordered(tenant: str) -> None:
    svc = service()
    session = svc.submit(request(tenant_id=tenant))
    sid = session.session_id
    rgb, width, height = svc.variation_image(sid, tenant, "p-1", 0)
    assert (width, height) == (W, H) and len(rgb) == 3 * W * H
    assert rgb == session.variations[0].image
    with pytest.raises(SessionNotFoundError):
        svc.variation_image(sid, tenant, "p-2", 0)
    other = "dev-local" if tenant == "local" else "local"
    with pytest.raises(SessionNotFoundError):
        svc.variation_image(sid, other, "p-1", 0)
    bad_indexes: tuple[Any, ...] = (-1, 1, 99, True, "0", 0.0)
    for bad in bad_indexes:
        with pytest.raises(VariationIndexOutOfRangeError):
            svc.variation_image(sid, tenant, "p-1", bad)
    svc.choose(sid, tenant, "p-1", 0)
    with pytest.raises(InvalidSessionStateError):
        svc.variation_image(sid, tenant, "p-1", 0)


def test_overlay_never_touches_base_and_rollback_restores() -> None:
    svc = service()
    session = svc.submit(request())
    applied = svc.choose(session.session_id, "local", "p-1", 0)
    edited = svc.effective_image("id-0", "local", "p-1")
    assert edited != BASE_DATA and applied.base.data == BASE_DATA
    assert applied.overlay is not None and applied.overlay.base_sha256 == applied.base.sha256
    rolled = svc.rollback(session.session_id, "local", "p-1")
    assert rolled.state == SESSION_ROLLED_BACK
    assert svc.effective_image(session.session_id, "local", "p-1") == BASE_DATA
    with pytest.raises(InvalidSessionStateError):
        svc.rollback(session.session_id, "local", "p-1")


def test_session_of_another_tenant_is_not_found() -> None:
    svc = service()
    session = svc.submit(request())
    for call in (lambda: svc.choose(session.session_id, "dev-local", "p-1", 0),
                 lambda: svc.rollback(session.session_id, "dev-local", "p-1"),
                 lambda: svc.effective_image(session.session_id, "dev-local", "p-1")):  # fmt: skip
        with pytest.raises(SessionNotFoundError):
            call()


def test_base_integrity_is_checked() -> None:
    svc = service()
    session = svc.submit(request())
    svc.choose(session.session_id, "local", "p-1", 0)
    stored = svc._store.get("local", "p-1", session.session_id)  # noqa: SLF001
    assert isinstance(stored, QuickEditSession)
    from dataclasses import replace

    svc._store.replace(
        stored, replace(stored, base=replace(stored.base, data=b"\x00" * len(BASE_DATA)))
    )  # noqa: SLF001
    with pytest.raises(BaseIntegrityError):
        svc.effective_image(session.session_id, "local", "p-1")


def test_license_denied_stops_before_any_stage() -> None:
    editor = Editor()
    with pytest.raises(LicenseDeniedError):
        service(editor, Gate(False)).submit(request())
    assert editor.seeds == []


def test_router_refusal_is_a_clear_error_not_success() -> None:
    with pytest.raises(EditRefusedError) as raised:
        service(Editor("REFUSED")).submit(request())
    assert raised.value.reason_codes == ("MANIFEST_EXECUTION_INELIGIBLE",)
    with pytest.raises(EditBackendError):
        service(Editor("FAILED")).submit(request())


def test_edit_outside_mask_is_rejected() -> None:
    with pytest.raises(OverlayViolationError):
        service(Editor("OUTSIDE")).submit(request())


def test_client_payload_rejects_reserved_and_server_ids() -> None:
    good = {"instruction": "x", "base_id": "b", "mask_id": "m", "source_id": "s"}
    assert parse_quick_edit_payload(good) == good
    for extra in (
        {"planner_backend_id": "x"},
        {"model_manifest_id": "no-model-user-mask"},
        {"tenant_id": "local"},
    ):
        with pytest.raises(InvalidQuickEditRequestError):
            parse_quick_edit_payload({**good, **extra})
    with pytest.raises(ReservedIdRejectedError):
        parse_quick_edit_payload({**good, "base_id": "no-model-direct-request"})
    with pytest.raises(InvalidQuickEditRequestError):
        parse_quick_edit_payload({"instruction": "x"})


def test_runs_inside_the_existing_job_service() -> None:
    from types import SimpleNamespace

    job = SimpleNamespace(project_id="proj-1", organization_id="org-1", tenant_id="uuid-local")
    noop: Any = SimpleNamespace()
    slugs = {"uuid-local": "local", "uuid-dev": "dev-local"}.get
    jobs = EditJobService(noop, noop, quick_edit=service(), tenant_slug_for=slugs)  # type: ignore[arg-type]
    assert jobs.quick_edit(job, request()).state == SESSION_AWAITING_CHOICE  # type: ignore[arg-type]
    other_project = SimpleNamespace(
        project_id="other", organization_id="org-1", tenant_id="uuid-local"
    )
    with pytest.raises(CrossTenantInputError):
        jobs.quick_edit(other_project, request())  # type: ignore[arg-type]
    with pytest.raises(RuntimeError):
        EditJobService(noop, noop).quick_edit(job, request())  # type: ignore[arg-type]


def test_job_tenant_must_match_the_request_tenant() -> None:
    from types import SimpleNamespace

    noop: Any = SimpleNamespace()
    slugs = {"uuid-local": "local", "uuid-dev": "dev-local"}.get
    jobs = EditJobService(noop, noop, quick_edit=service(), tenant_slug_for=slugs)  # type: ignore[arg-type]
    other = SimpleNamespace(project_id="proj-1", organization_id="org-1", tenant_id="uuid-dev")
    with pytest.raises(CrossTenantInputError):  # job of dev-local, request of local
        jobs.quick_edit(other, request())  # type: ignore[arg-type]
    unknown = SimpleNamespace(project_id="proj-1", organization_id="org-1", tenant_id="uuid-x")
    with pytest.raises(CrossTenantInputError):
        jobs.quick_edit(unknown, request())  # type: ignore[arg-type]
    no_map = EditJobService(noop, noop, quick_edit=service())  # fail closed without mapping
    with pytest.raises(CrossTenantInputError):
        no_map.quick_edit(other, request())  # type: ignore[arg-type]
