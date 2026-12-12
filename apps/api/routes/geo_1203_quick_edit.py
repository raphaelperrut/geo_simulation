"""GEO-1203 Quick Edit HTTP adapter (API only).

The use case runs in the existing job worker flow through ``EditJobService.quick_edit``; this
adapter only validates, authorizes the tenant and maps typed errors to problem responses.
The service and the inputs loader are injected on ``app.state`` by the composition root
(``apps.api.geo_1203_quick_edit_wiring``); without them the endpoints fail closed (501).
"""

from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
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
    QuickEditRequest,
    QuickEditService,
    QuickEditSession,
    SessionNotFoundError,
    TenantNotAllowedError,
    VariationIndexOutOfRangeError,
    parse_quick_edit_payload,
)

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


@router.post(
    "/projects/{project_id}/quick-edits",
    status_code=201,
    response_model=QuickEditSessionV1,
    responses=_RESPONSES,
)
def submit_quick_edit(
    request: Request,
    project_id: str,
    payload: QuickEditRequestV1,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> Any:
    service, inputs = _service(request), getattr(request.app.state, "quick_edit_inputs", None)
    if service is None or inputs is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        parse_quick_edit_payload(payload.model_dump())  # reserved / server ids are rejected
        loaded = inputs.load(tenant, project_id, payload.base_id, payload.mask_id)
        if loaded is None:
            raise CrossTenantInputError("base or mask not found for this tenant/project")
        base, mask = loaded
        request_id = f"req-{uuid4().hex}"
        return _view(
            service.submit(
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
    except QuickEditError as exc:
        return _error(exc)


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
) -> Any:
    service = _service(request)
    if service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        return _view(service.choose(session_id, tenant, payload.index))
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
) -> Any:
    service = _service(request)
    if service is None:
        return _problem(501, "QUICK_EDIT_NOT_CONFIGURED", "Quick Edit não configurado.")
    try:
        return _view(service.rollback(session_id, tenant))
    except QuickEditError as exc:
        return _error(exc)
