"""GEO-1203 Quick Edit HTTP adapter (API only).

Submission validates the scope, persists a session and enqueues a Processing job.
This adapter maps typed errors to problem responses.
The service and the inputs loader are injected on ``app.state`` by the composition root
(``apps.api.geo_1203_quick_edit_wiring``); without them the endpoints fail closed (501).
"""

import struct
import zlib
from typing import Annotated, Any
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Path, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.geo_1203_license_gate import (
    LICENSE_TEXT_HASH_PATTERN,
    LicenseAcceptanceError,
    LicenseHashMismatchError,
)
from apps.api.routes.geo_0901_configurar_redis_worker import (
    Gate,
    _check_project,
    _guarded,
    get_job_service,
    job_broker_configured,
)
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from apps.api.schemas.geo_0901_configurar_redis_worker import (
    JOB_QUEUES,
    QUICK_EDIT_JOB_TYPE,
    QuickEditJobPayload,
)
from apps.api.schemas.geo_1203_quick_edit import (
    QuickEditChoiceV1,
    QuickEditRequestV1,
    QuickEditSessionV1,
    VariationLineageV1,
)
from contexts.editing.application.geo_1203_quick_edit import (
    CrossTenantInputError,
    EditBackendError,
    EditRefusedError,
    InvalidQuickEditRequestError,
    InvalidSessionStateError,
    LicenseDeniedError,
    OverlayViolationError,
    QuickEditError,
    QuickEditInputs,
    QuickEditRequest,
    QuickEditService,
    QuickEditSession,
    SessionNotFoundError,
    TenantNotAllowedError,
    VariationIndexOutOfRangeError,
    parse_quick_edit_payload,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7

router = APIRouter(tags=["quick-edit"])
_STATUS: dict[type[QuickEditError], int] = {
    TenantNotAllowedError: 403,
    LicenseDeniedError: 403,
    CrossTenantInputError: 404,  # same answer as "not found": no cross-tenant oracle
    SessionNotFoundError: 404,
    InvalidQuickEditRequestError: 422,
    VariationIndexOutOfRangeError: 422,
    InvalidSessionStateError: 409,
    EditRefusedError: 422,  # typed router refusal, never turned into success
    EditBackendError: 502,
    OverlayViolationError: 502,
}
_RESPONSES: dict[int | str, dict[str, Any]] = {
    status: {
        "description": description,
        "content": {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}},
    }
    for status, description in (
        (401, "Autenticação necessária."),
        (403, "Acesso negado ou licença não atestada."),
        (404, "Entrada ou sessão não encontrada."),
        (409, "Estado de sessão inválido."),
        (422, "Requisição inválida ou recusa tipada do roteador."),
        (501, "Quick Edit não configurado neste worker."),
        (502, "Falha do backend de edição."),
    )
}


def _problem(status: int, code: str, detail: str, extra: dict[str, Any] | None = None) -> Any:
    body = ProblemDetails(
        type=f"urn:geosim:problem:v1:{code.lower()}",
        status=status,
        code=code,
        title=code.replace("_", " ").title(),
        detail=detail,
        correlation_id=f"cor_{uuid4().hex}",
    ).model_dump()
    if extra:
        body.update(extra)
    return JSONResponse(body, status_code=status, media_type="application/problem+json")


def _error(exc: QuickEditError) -> Any:
    status = next((s for t, s in _STATUS.items() if isinstance(exc, t)), 500)
    extra: dict[str, Any] | None = None
    if isinstance(exc, EditRefusedError):
        extra = {
            "reason_codes": list(exc.reason_codes),
            "refusal_hash": exc.refusal_hash,
            "audit_id": exc.audit_id,
        }
    return _problem(status, exc.code, str(exc), extra)


def _view(session: QuickEditSession) -> QuickEditSessionV1:
    return QuickEditSessionV1(
        session_id=session.session_id,
        state=session.state,
        base_sha256=session.base.sha256,
        overlay_active=bool(session.overlay and session.overlay.active),
        variations=[
            VariationLineageV1(
                lineage_id=v.lineage.lineage_id,
                index=v.lineage.index,
                seed=v.lineage.seed,
                prompt_bundle_hash=v.lineage.prompt_bundle_hash,
                backend_id=v.lineage.backend_id,
                model_version=v.lineage.model_version,
                routing_decision_hash=v.lineage.routing_decision_hash,
                audit_id=v.lineage.audit_id,
                plan_hash=v.lineage.plan_hash,
                state=v.lineage.state,
            )
            for v in session.variations
        ],
    )


def _service(request: Request) -> QuickEditService | None:
    service: QuickEditService | None = getattr(request.app.state, "quick_edit_service", None)
    return service


class QuickEditAccepted(BaseModel):
    session_id: UUID
    job_id: UUID


class OwnerLicenseAcceptance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    license_text_hash: str = Field(pattern=LICENSE_TEXT_HASH_PATTERN, min_length=64, max_length=64)


class OwnerLicenseAccepted(BaseModel):
    attestation_id: UUID


@router.post(
    "/projects/{project_id}/quick-edits",
    status_code=202,
    response_model=QuickEditAccepted,
    responses=_RESPONSES,
)
def submit_quick_edit(
    request: Request,
    project_id: str,
    payload: QuickEditRequestV1,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
    gate: Gate,
) -> Any:
    service = _service(request)
    inputs: QuickEditInputs | None = getattr(request.app.state, "quick_edit_inputs", None)
    if service is None or inputs is None or not job_broker_configured():
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        project_uuid = UUID(project_id)
    except ValueError:
        return _problem(404, "PROJECT_NOT_FOUND", "Projeto não encontrado.")
    project_id = str(project_uuid)
    try:
        parse_quick_edit_payload(payload.model_dump())
        with _guarded():
            _check_project(gate, tenant, principal.organization_id, project_uuid)
        loaded = inputs.load(
            tenant, project_id, payload.source_id, payload.base_id, payload.mask_id
        )
        if loaded is None:
            raise CrossTenantInputError("base or mask not found for this tenant/project")
        base, mask = loaded
        jobs = get_job_service()
        request_id = f"req-{uuid4().hex}"
        session_id = UUID(
            service.prepare(
                QuickEditRequest(
                    request_id=request_id,
                    tenant_id=tenant,
                    organization_id=principal.organization_id,
                    project_id=project_id,
                    principal_id=principal.principal_id,
                    source_id=payload.source_id,
                    instruction=payload.instruction,
                    base=base,
                    mask=mask,
                    variations=payload.variations,
                    correlation_id=request_id,
                )
            )
        )
        with _guarded():
            record = jobs.create_job(
                tenant_id=derive_uuid7("tenant", tenant),
                organization_id=derive_uuid7("organization", principal.organization_id),
                project_id=derive_uuid7("project", project_id),
                job_type=QUICK_EDIT_JOB_TYPE,
                queue=JOB_QUEUES[QUICK_EDIT_JOB_TYPE],
                payload=QuickEditJobPayload(
                    session_id=session_id, owner_principal_id=principal.principal_id
                ).model_dump(mode="json"),
                idempotency_key=f"quick-edit:{session_id}",
            )
        return QuickEditAccepted(session_id=session_id, job_id=record.job_id)
    except QuickEditError as exc:
        return _error(exc)


class OwnerLicenseTerms(BaseModel):
    license_text: str
    license_text_hash: str = Field(pattern=LICENSE_TEXT_HASH_PATTERN, min_length=64, max_length=64)


@router.get(
    "/projects/{project_id}/sources/{source_id}/license-terms",
    response_model=OwnerLicenseTerms,
    responses={status: _RESPONSES[status] for status in (401, 404, 501)},
)
def read_quick_edit_license_terms(
    request: Request,
    project_id: UUID,
    source_id: str,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
    gate: Gate,
) -> Any:
    """Read-only, authenticated, tenant-scoped text and hash of the source license terms."""
    license_service = getattr(request.app.state, "quick_edit_license", None)
    if license_service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
    found = license_service.terms(tenant, principal.organization_id, source_id)
    if found is None:
        return _problem(404, "LICENSE_TERMS_NOT_FOUND", "Termos da licença não cadastrados.")
    return OwnerLicenseTerms(license_text=found[0], license_text_hash=found[1])


@router.post(
    "/projects/{project_id}/sources/{source_id}/license-acceptance",
    status_code=201,
    response_model=OwnerLicenseAccepted,
    responses={
        **{status: _RESPONSES[status] for status in (401, 404, 422, 501)},
        409: {**_RESPONSES[409], "description": "Texto de licença divergente."},
    },
)
def accept_quick_edit_license(
    request: Request,
    project_id: UUID,
    source_id: str,
    payload: OwnerLicenseAcceptance,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
    gate: Gate,
) -> Any:
    license_service = getattr(request.app.state, "quick_edit_license", None)
    if license_service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
    try:
        attestation_id = license_service.accept(
            tenant,
            principal.organization_id,
            principal.principal_id,
            str(project_id),
            source_id,
            payload.license_text_hash,
        )
    except LicenseHashMismatchError:
        return _problem(409, "LICENSE_HASH_MISMATCH", "O texto da licença mudou.")
    except LicenseAcceptanceError:
        return _problem(404, "SOURCE_NOT_FOUND", "Fonte não encontrada.")
    return OwnerLicenseAccepted(attestation_id=attestation_id)


@router.post(
    "/quick-edits/{session_id}/choice",
    response_model=QuickEditSessionV1,
    responses=_RESPONSES,
)
def choose_variation(
    request: Request,
    session_id: str,
    payload: QuickEditChoiceV1,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> Any:
    service = _service(request)
    if service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        return _view(service.choose(session_id, tenant, principal.principal_id, payload.index))
    except QuickEditError as exc:
        return _error(exc)


@router.post(
    "/quick-edits/{session_id}/rollback",
    response_model=QuickEditSessionV1,
    responses=_RESPONSES,
)
def rollback_quick_edit(
    request: Request,
    session_id: str,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> Any:
    service = _service(request)
    if service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        return _view(service.rollback(session_id, tenant, principal.principal_id))
    except QuickEditError as exc:
        return _error(exc)


_PNG_HEADERS = {"Cache-Control": "private, no-store", "Pragma": "no-cache", "Expires": "0"}


def _png_chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _rgb_to_png(rgb: bytes, width: int, height: int) -> bytes:
    """RGB 8-bit, non-interlaced PNG with no metadata chunks."""
    stride = 3 * width
    raw = b"".join(b"\x00" + rgb[y * stride : (y + 1) * stride] for y in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(raw))
        + _png_chunk(b"IEND", b"")
    )


@router.get(
    "/quick-edits/{session_id}/variations/{index}/image",
    response_class=Response,
    responses={
        **_RESPONSES,
        200: {"description": "Imagem PNG da variação.", "content": {"image/png": {}}},
    },
)
def variation_image(
    request: Request,
    session_id: str,
    index: Annotated[int, Path(ge=0, le=2)],
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> Any:
    service = _service(request)
    if service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        rgb, width, height = service.variation_image(
            session_id, tenant, principal.principal_id, index
        )
    except QuickEditError as exc:
        return _error(exc)
    return Response(_rgb_to_png(rgb, width, height), media_type="image/png", headers=_PNG_HEADERS)
