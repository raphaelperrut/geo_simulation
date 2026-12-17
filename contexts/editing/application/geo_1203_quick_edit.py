"""GEO-1203@1.9 Quick Edit use case (Editing, application layer; API/backend only).

Flow (ADR-081/031, no exception): user instruction -> deterministic "direct plan" stage
(local ``PlannerStage`` port, PlannerResult.v1) -> user mask materialized by the mask stage
(GEO-0801 ``mask.segment.v1``) -> PromptBundle compilation -> router -> (admitted only)
immutable ExecutionPlan -> image edit backend -> router audit. A router refusal emits no plan.
Kimi and SAM never take part.

Everything outside Editing is reached through the local ports below; this module imports no
adapter and no other context. The composition root wires the ports.

Invariants:
- The base image is immutable: the service keeps its own copy and its SHA-256. The edit only
  becomes an ``Overlay`` after an explicit choice; rollback returns the base bytes.
- Variations: default 1, maximum configurable (<= 3), a distinct seed and its own lineage each.
  Nothing is applied before ``choose``; the non chosen ones are discarded (lineage closed).
- A typed router/backend refusal becomes a typed error. No fallback, no mock, no swallowed error.
- "No model" ids are assigned on the server; a client payload carrying them is rejected.
"""

import hashlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import uuid4

from contexts.editing.application.geo_1605_output_image_validator import (
    OUTPUT_OK,
    validate_output_image,
)

DEFAULT_VARIATIONS = 1
MAX_VARIATIONS_LIMIT = 3
ALLOWED_TENANTS = ("local", "dev-local")
LICENSE_POLICY_VERSION_GOOGLE = "v2"  # ORIGINAL ProviderPolicy version: attestation and lineage
RESERVED_NO_MODEL_IDS = frozenset(
    {"direct-request-planner-v1", "no-model-direct-request", "no-model-user-mask"}
)
SERVER_ONLY_FIELDS = frozenset(
    {
        "planner_backend_id",
        "model_manifest_id",
        "backend_id",
        "capability_manifest_id",
        "fallback_used",
        "seed",
        "policy_version",
        "tenant_id",
        "organization_id",
        "principal_id",
    }
)
CLIENT_FIELDS = frozenset(
    {"instruction", "source_id", "base_id", "mask_id", "variations", "project_id"}
)
MAX_INSTRUCTION_CHARS = 1000
PENDING, CHOSEN, DISCARDED = "PENDING", "CHOSEN", "DISCARDED"
SESSION_AWAITING_CHOICE, SESSION_APPLIED, SESSION_ROLLED_BACK = (
    "AWAITING_CHOICE",
    "APPLIED",
    "ROLLED_BACK",
)


class QuickEditError(ValueError):
    """Base of every typed Quick Edit error (maps to a clear API error)."""

    code = "QUICK_EDIT_ERROR"


class InvalidQuickEditRequestError(QuickEditError):
    code = "INVALID_REQUEST"


class ReservedIdRejectedError(InvalidQuickEditRequestError):
    code = "RESERVED_ID_REJECTED"


class TenantNotAllowedError(QuickEditError):
    code = "TENANT_NOT_ALLOWED"


class CrossTenantInputError(QuickEditError):
    code = "INPUT_NOT_OWNED"


class LicenseDeniedError(QuickEditError):
    code = "LICENSE_DENIED"


class EditRefusedError(QuickEditError):
    """The router refused every candidate (e.g. MANIFEST_EXECUTION_INELIGIBLE)."""

    code = "EDIT_REFUSED"

    def __init__(self, reason_codes: Sequence[str], refusal_hash: str, audit_id: str) -> None:
        self.reason_codes = tuple(reason_codes)
        self.refusal_hash = refusal_hash
        self.audit_id = audit_id
        super().__init__(f"edit refused by the router: {', '.join(self.reason_codes)}")


class EditBackendError(QuickEditError):
    code = "EDIT_BACKEND_FAILED"

    def __init__(self, reason_code: str) -> None:
        self.reason_code = reason_code
        super().__init__(f"edit backend failed: {reason_code}")


class OverlayViolationError(QuickEditError):
    code = "OVERLAY_VIOLATION"


class SessionNotFoundError(QuickEditError):
    code = "SESSION_NOT_FOUND"


class VariationIndexOutOfRangeError(QuickEditError):
    code = "VARIATION_INDEX_OUT_OF_RANGE"


class InvalidSessionStateError(QuickEditError):
    code = "INVALID_SESSION_STATE"


class BaseIntegrityError(QuickEditError):
    code = "BASE_INTEGRITY"


@dataclass(frozen=True, slots=True)
class BaseImage:
    """Immutable base patch (RGB, row-major, 3 bytes per pixel)."""

    base_id: str
    tenant_id: str
    project_id: str
    width: int
    height: int
    data: bytes
    crs: str
    transform: tuple[float, float, float, float, float, float]

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


@dataclass(frozen=True, slots=True)
class UserMaskInput:
    """Mask the user already drew (GEO-0703), bound to the base and the tenant."""

    mask_id: str
    tenant_id: str
    base_id: str
    width: int
    height: int
    data: bytes


@dataclass(frozen=True, slots=True)
class QuickEditRequest:
    request_id: str
    tenant_id: str
    organization_id: str
    project_id: str
    principal_id: str
    source_id: str
    instruction: str
    base: BaseImage
    mask: UserMaskInput
    variations: int = DEFAULT_VARIATIONS
    correlation_id: str = ""


@dataclass(frozen=True, slots=True)
class LicenseDecision:
    allowed: bool
    policy_version: str = ""  # ORIGINAL version ("v2" for Google); never the snapshot form
    attestation_id: str | None = None


@dataclass(frozen=True, slots=True)
class MaskResult:
    width: int
    height: int
    data: bytes
    input_hash: str
    backend_id: str
    capability_manifest_id: str
    model_manifest_id: str
    model_version: str


@dataclass(frozen=True, slots=True)
class CompiledPrompt:
    bundle: Mapping[str, Any]
    content_hash: str  # integrity.payload_hash: hash of the real bundle content


@dataclass(frozen=True, slots=True)
class EditResult:
    image: bytes
    backend_id: str
    model_version: str
    routing_decision_hash: str
    audit_id: str
    plan: Mapping[str, Any]  # materialized only after the router admitted the edit
    plan_hash: str
    kind: str = "OK"


@dataclass(frozen=True, slots=True)
class EditRefusal:
    reason_codes: tuple[str, ...]
    refusal_hash: str
    audit_id: str
    kind: str = "REFUSED"


@dataclass(frozen=True, slots=True)
class EditFailure:
    reason_code: str
    kind: str = "FAILED"


class QuickEditInputs(Protocol):
    """Resolve immutable artifacts using the authorized tenant, project and source."""

    def load(
        self, tenant_id: str, project_id: str, source_id: str, base_id: str, mask_id: str
    ) -> tuple[BaseImage, UserMaskInput] | None: ...


class PlannerStage(Protocol):
    """Deterministic "direct plan": PlannerResult.v1 valid against its schema, no model."""

    def plan(self, request_id: str, instruction: str) -> Mapping[str, Any]: ...


class LicenseGate(Protocol):
    """Server-side license gate (guard_edit + persisted LicenseAttestation)."""

    def authorize(self, request: QuickEditRequest) -> LicenseDecision: ...


class MaskStage(Protocol):
    """GEO-0801 mask.segment.v1 (UserMaskBackend): materializes the user mask."""

    def materialize(self, request: QuickEditRequest) -> MaskResult: ...


class PromptStage(Protocol):
    """ExecutionPlan + PromptBundle compilation, with the snapshot policy mapping."""

    def compile(
        self,
        request: QuickEditRequest,
        planner_result: Mapping[str, Any],
        mask: MaskResult,
        license: LicenseDecision,
        seed: int,
        index: int,
    ) -> CompiledPrompt: ...


class EditStage(Protocol):
    """Router -> image.edit.v1 backend -> router audit. Refusals are returned, never hidden."""

    def edit(
        self,
        request: QuickEditRequest,
        mask: MaskResult,
        compiled: CompiledPrompt,
        license: LicenseDecision,
        seed: int,
        planner_result: Mapping[str, Any],
    ) -> Any:
        """Return an object with ``kind`` in OK (EditResult), REFUSED or FAILED (same shapes)."""
        ...


@dataclass(frozen=True, slots=True)
class VariationLineage:
    lineage_id: str
    session_id: str
    index: int
    seed: int
    prompt_bundle_hash: str
    backend_id: str
    model_version: str
    mask_input_hash: str
    routing_decision_hash: str
    audit_id: str
    plan_hash: str
    planner_result_id: str
    base_sha256: str
    license_policy_version: str  # original "v2"
    attestation_id: str | None
    state: str = PENDING


@dataclass(frozen=True, slots=True)
class Variation:
    lineage: VariationLineage
    image: bytes | None  # dropped when discarded


@dataclass(frozen=True, slots=True)
class Overlay:
    """Reversible layer over the immutable base; never written into the base."""

    overlay_id: str
    base_sha256: str
    mask_input_hash: str
    image: bytes
    lineage: VariationLineage
    active: bool = True


@dataclass(frozen=True, slots=True)
class QuickEditSession:
    session_id: str
    tenant_id: str
    owner_principal_id: str
    organization_id: str
    project_id: str
    base: BaseImage  # immutable snapshot owned by the session
    mask: bytes
    variations: tuple[Variation, ...]
    state: str = SESSION_AWAITING_CHOICE
    overlay: Overlay | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class PendingQuickEdit:
    session_id: str
    request: QuickEditRequest
    refusal: EditRefusal | None = None


SessionEntry = PendingQuickEdit | QuickEditSession


def session_key(entry: SessionEntry) -> tuple[str, str, str]:
    if isinstance(entry, PendingQuickEdit):
        return entry.request.tenant_id, entry.request.principal_id, entry.session_id
    return entry.tenant_id, entry.owner_principal_id, entry.session_id


class SessionStore(Protocol):
    def get(self, tenant_id: str, principal_id: str, session_id: str) -> SessionEntry | None: ...

    def create(self, entry: SessionEntry) -> None: ...

    def replace(self, previous: SessionEntry, updated: SessionEntry) -> bool: ...


def parse_quick_edit_payload(payload: object) -> dict[str, Any]:
    """Validate the client JSON: exact allowed keys; reserved/server ids are rejected."""
    if not isinstance(payload, Mapping):
        raise InvalidQuickEditRequestError("payload must be an object")
    keys = set(payload)
    if not all(isinstance(k, str) for k in keys):
        raise InvalidQuickEditRequestError("payload keys must be strings")
    if keys & SERVER_ONLY_FIELDS:
        raise ReservedIdRejectedError("server-assigned fields are never accepted from the client")
    for value in payload.values():
        if isinstance(value, str) and value in RESERVED_NO_MODEL_IDS:
            raise ReservedIdRejectedError("reserved no-model ids are never accepted")
    if keys - CLIENT_FIELDS or not {"instruction", "base_id", "mask_id", "source_id"} <= keys:
        raise InvalidQuickEditRequestError("unexpected or missing payload fields")
    return dict(payload)


def derive_seed(request_id: str, index: int, salt: int = 0) -> int:
    digest = hashlib.sha256(f"{request_id}|{index}|{salt}".encode()).digest()
    return int.from_bytes(digest[:8], "big") & 0x7FFFFFFFFFFFFFFF


def outside_mask_unchanged(base: bytes, edited: bytes, mask: bytes) -> bool:
    if len(base) != len(edited) or len(base) != 3 * len(mask):
        return False
    return all(
        base[3 * i : 3 * i + 3] == edited[3 * i : 3 * i + 3]
        for i, selected in enumerate(mask)
        if not selected
    )


class QuickEditService:
    """Use case; runs inside the existing 1.8 job worker (no scheduler of its own)."""

    def __init__(
        self,
        *,
        planner: PlannerStage,
        license_gate: LicenseGate,
        masks: MaskStage,
        prompts: PromptStage,
        editor: EditStage,
        store: SessionStore,
        max_variations: int = MAX_VARIATIONS_LIMIT,
        allowed_tenants: Sequence[str] = ALLOWED_TENANTS,
        new_id: Callable[[], str] = lambda: str(uuid4()),
    ) -> None:
        if not 1 <= max_variations <= MAX_VARIATIONS_LIMIT:
            raise ValueError(f"max_variations must be 1..{MAX_VARIATIONS_LIMIT}")
        self._planner, self._license, self._masks = planner, license_gate, masks
        self._prompts, self._editor = prompts, editor
        self._store = store
        self._max, self._tenants, self._new_id = max_variations, tuple(allowed_tenants), new_id

    # -- validation -----------------------------------------------------------------------
    def _validate(self, request: QuickEditRequest) -> None:
        if request.tenant_id not in self._tenants:
            raise TenantNotAllowedError(f"tenant {request.tenant_id!r} is not allowed")
        text = request.instruction
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_INSTRUCTION_CHARS:
            raise InvalidQuickEditRequestError("instruction must be 1..1000 characters")
        n = request.variations
        if type(n) is not int or not 1 <= n <= self._max:
            raise InvalidQuickEditRequestError(f"variations must be 1..{self._max}")
        base, mask = request.base, request.mask
        if base.tenant_id != request.tenant_id or mask.tenant_id != request.tenant_id:
            raise CrossTenantInputError("base or mask belongs to another tenant")
        if base.project_id != request.project_id or mask.base_id != base.base_id:
            raise CrossTenantInputError("mask or base does not belong to this project/base")
        if (mask.width, mask.height) != (base.width, base.height):
            raise InvalidQuickEditRequestError("mask and base dimensions differ")
        if len(base.data) != 3 * base.width * base.height:
            raise InvalidQuickEditRequestError("base data does not match its dimensions")

    def _authorize(self, request: QuickEditRequest) -> LicenseDecision:
        self._validate(request)
        decision = self._license.authorize(request)
        if not decision.allowed:
            raise LicenseDeniedError("edit denied by the license gate")
        return decision

    def prepare(self, request: QuickEditRequest) -> str:
        """Validate and persist immutable inputs before publishing a job."""
        self._authorize(request)
        session_id = self._new_id()
        self._store.create(PendingQuickEdit(session_id, request))
        return session_id

    def run_prepared(
        self,
        session_id: str,
        tenant_id: str,
        principal_id: str,
        scope_matches: Callable[[str, str], bool],
        before_edit: Callable[[], None],
        before_publish: Callable[[], None],
    ) -> None:
        entry = self._entry(session_id, tenant_id, principal_id)
        organization = (
            entry.request.organization_id
            if isinstance(entry, PendingQuickEdit)
            # Completed sessions keep their original organization for safe retries.
            else (entry.organization_id)
        )
        project = (
            entry.request.project_id if isinstance(entry, PendingQuickEdit) else entry.project_id
        )
        if not scope_matches(organization, project):
            raise SessionNotFoundError("session not found")
        if isinstance(entry, QuickEditSession):
            return  # The worker may have committed the session before losing its job lease.
        if entry.refusal is not None:
            raise EditRefusedError(
                entry.refusal.reason_codes, entry.refusal.refusal_hash, entry.refusal.audit_id
            )
        decision = self._authorize(entry.request)
        try:
            result = self._execute(entry.session_id, entry.request, decision, before_edit)
        except EditRefusedError as error:
            before_publish()
            refusal = EditRefusal(error.reason_codes, error.refusal_hash, error.audit_id)
            self._replace(entry, replace(entry, refusal=refusal))
            raise
        before_publish()
        self._replace(entry, result)

    def submit(self, request: QuickEditRequest) -> QuickEditSession:
        """Synchronous application entry point for the existing EditJob service."""
        decision = self._authorize(request)
        session = self._execute(self._new_id(), request, decision, lambda: None)
        self._store.create(session)
        return session

    def _execute(
        self,
        session_id: str,
        request: QuickEditRequest,
        license_decision: LicenseDecision,
        before_edit: Callable[[], None],
    ) -> QuickEditSession:
        planner_result = self._planner.plan(request.request_id, request.instruction)
        mask = self._masks.materialize(request)
        base_sha = request.base.sha256
        seeds: list[int] = []
        variations: list[Variation] = []
        for index in range(request.variations):
            salt = 0
            seed = derive_seed(request.request_id, index)
            while seed in seeds:  # distinct seed per variation, never reused
                salt += 1
                seed = derive_seed(request.request_id, index, salt)
            seeds.append(seed)
            compiled = self._prompts.compile(
                request, planner_result, mask, license_decision, seed, index
            )
            before_edit()
            outcome = self._editor.edit(
                request, mask, compiled, license_decision, seed, planner_result
            )
            kind = getattr(outcome, "kind", None)
            if kind == "REFUSED":
                raise EditRefusedError(outcome.reason_codes, outcome.refusal_hash, outcome.audit_id)
            if kind == "FAILED":
                raise EditBackendError(outcome.reason_code)
            if kind != "OK":
                raise EditBackendError("OUTPUT_INVALID")
            # GEO-1605: refuse empty/error-body/corrupt/wrong-size output before any use.
            # Only the stable code reaches the error; never the refused content.
            output_code = validate_output_image(
                outcome.image, request.base.width, request.base.height, 3, encoded=False
            )
            if output_code != OUTPUT_OK:
                raise EditBackendError(output_code)
            if not outside_mask_unchanged(request.base.data, outcome.image, mask.data):
                raise OverlayViolationError("edit changed pixels outside the mask")
            lineage = VariationLineage(
                lineage_id=self._new_id(),
                session_id=session_id,
                index=index,
                seed=seed,
                prompt_bundle_hash=compiled.content_hash,
                backend_id=outcome.backend_id,
                model_version=outcome.model_version,
                mask_input_hash=mask.input_hash,
                routing_decision_hash=outcome.routing_decision_hash,
                audit_id=outcome.audit_id,
                plan_hash=outcome.plan_hash,
                planner_result_id=str(planner_result["planner_result_id"]),
                base_sha256=base_sha,
                license_policy_version=license_decision.policy_version,
                attestation_id=license_decision.attestation_id,
            )
            variations.append(Variation(lineage, bytes(outcome.image)))
        return QuickEditSession(
            session_id=session_id,
            tenant_id=request.tenant_id,
            owner_principal_id=request.principal_id,
            organization_id=request.organization_id,
            project_id=request.project_id,
            base=replace(request.base, data=bytes(request.base.data)),
            mask=bytes(mask.data),
            variations=tuple(variations),
        )

    def _replace(self, previous: SessionEntry, updated: SessionEntry) -> None:
        if not self._store.replace(previous, updated):
            raise InvalidSessionStateError("session changed concurrently")

    def _entry(self, session_id: str, tenant_id: str, principal_id: str) -> SessionEntry:
        entry = self._store.get(tenant_id, principal_id, session_id)
        if entry is None or session_key(entry) != (tenant_id, principal_id, session_id):
            raise SessionNotFoundError("session not found")
        return entry

    def _owned(self, session_id: str, tenant_id: str, principal_id: str) -> QuickEditSession:
        session = self._entry(session_id, tenant_id, principal_id)
        if isinstance(session, PendingQuickEdit):
            if session.refusal is not None:
                refusal = session.refusal
                raise EditRefusedError(refusal.reason_codes, refusal.refusal_hash, refusal.audit_id)
            raise InvalidSessionStateError("session is awaiting job execution")
        if session.overlay is not None and session.overlay.base_sha256 != session.base.sha256:
            raise BaseIntegrityError("overlay does not match the base")
        return session

    def choose(
        self, session_id: str, tenant_id: str, principal_id: str, index: int
    ) -> QuickEditSession:
        """Explicit choice: the chosen variation becomes the overlay; the others are discarded."""
        session = self._owned(session_id, tenant_id, principal_id)
        if session.state != SESSION_AWAITING_CHOICE:
            raise InvalidSessionStateError("session already decided")
        if type(index) is not int or not 0 <= index < len(session.variations):
            raise VariationIndexOutOfRangeError(f"index must be 0..{len(session.variations) - 1}")
        chosen = session.variations[index]
        if chosen.image is None:
            raise InvalidSessionStateError("variation has no image")
        done = tuple(
            Variation(replace(v.lineage, state=CHOSEN), v.image)
            if v.lineage.index == index
            else Variation(replace(v.lineage, state=DISCARDED), None)
            for v in session.variations
        )
        overlay = Overlay(
            overlay_id=self._new_id(),
            base_sha256=session.base.sha256,
            mask_input_hash=chosen.lineage.mask_input_hash,
            image=chosen.image,
            lineage=done[index].lineage,
        )
        updated = replace(session, variations=done, state=SESSION_APPLIED, overlay=overlay)
        self._replace(session, updated)
        return updated

    def variation_image(
        self, session_id: str, tenant_id: str, principal_id: str, index: int
    ) -> tuple[bytes, int, int]:
        """Return ``(rgb, width, height)`` of a pending variation; ownership (404) comes first."""
        session = self._owned(session_id, tenant_id, principal_id)
        if session.state != SESSION_AWAITING_CHOICE:
            raise InvalidSessionStateError("session already decided")
        if type(index) is not int or not 0 <= index < len(session.variations):
            raise VariationIndexOutOfRangeError(f"index must be 0..{len(session.variations) - 1}")
        image = session.variations[index].image
        if image is None:
            raise InvalidSessionStateError("variation has no image")
        width, height = session.base.width, session.base.height
        if width <= 0 or height <= 0 or len(image) != 3 * width * height:
            raise BaseIntegrityError("variation image does not match the base geometry")
        return image, width, height

    def rollback(self, session_id: str, tenant_id: str, principal_id: str) -> QuickEditSession:
        session = self._owned(session_id, tenant_id, principal_id)
        if session.state != SESSION_APPLIED or session.overlay is None:
            raise InvalidSessionStateError("nothing to roll back")
        updated = replace(
            session, state=SESSION_ROLLED_BACK, overlay=replace(session.overlay, active=False)
        )
        self._replace(session, updated)
        return updated

    def effective_image(self, session_id: str, tenant_id: str, principal_id: str) -> bytes:
        """Base unless an active overlay exists; the base is never modified."""
        session = self._owned(session_id, tenant_id, principal_id)
        if session.overlay is not None and session.overlay.active:
            return session.overlay.image
        return session.base.data
