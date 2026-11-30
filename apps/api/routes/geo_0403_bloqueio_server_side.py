"""HTTP adapter for the server-side Catalog edit guard."""

from datetime import UTC, datetime
from typing import Annotated, NoReturn
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.routing import APIRoute
from fastapi.utils import generate_unique_id

from apps.api.dependencies import Principal, get_principal, get_tenant, new_uuid7
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from apps.api.schemas.geo_0403_bloqueio_server_side import EditRequestV1
from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.adapters.persistence.geo_0404_audit_log_de_fonte_externa import (
    SourceUsageAuditRepository,
)
from contexts.catalog.adapters.persistence.license_attestation_repository import (
    LicenseAttestationRepository,
)
from contexts.catalog.application.geo_0403_bloqueio_server_side import EditGuardResult, guard_edit
from contexts.catalog.domain.data_source import Scope
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)

EDIT_UNAVAILABLE = "Edição ainda não disponível."


def _operation_id(route: APIRoute) -> str:
    if route.path == "/v1/projects/{project_id}/edit":
        return "submitEdit"
    return generate_unique_id(route)


router = APIRouter(tags=["edit"], generate_unique_id_function=_operation_id)
_uow = UnitOfWork(TransactionManager(ConnectionFactory(TenantResolver())))
_catalog = SourcePolicyCatalog.default()


@router.post(
    "/projects/{project_id}/edit",
    status_code=501,
    response_model=None,
    response_class=Response,
    responses={
        status: {
            "description": description,
            "content": {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}},
        }
        for status, description in (
            (401, "Autenticação necessária."),
            (403, "Acesso negado."),
            (404, "Fonte não encontrada."),
            (422, "Requisição inválida."),
            (501, EDIT_UNAVAILABLE),
        )
    },
)
def submit_edit(
    request: Request,
    project_id: UUID,
    payload: EditRequestV1,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> NoReturn:
    correlation_id = f"cor_{uuid4().hex}"
    request.state.correlation_id = correlation_id
    try:
        with _uow.begin(tenant) as connection:
            result = guard_edit(
                DataSourceRepository(connection),
                LicenseAttestationRepository(connection),
                SourceUsageAuditRepository(connection, tenant_id=tenant),
                _catalog,
                scope=Scope(tenant, principal.organization_id),
                principal_id=principal.principal_id,
                project_id=str(project_id),
                source_id=payload.source_id,
                at=datetime.now(UTC),
                audit_id=new_uuid7(),
                correlation_id=correlation_id,
            )
    except Exception:
        raise HTTPException(status_code=403) from None

    if result is EditGuardResult.SOURCE_NOT_FOUND:
        raise HTTPException(status_code=404)
    if result is EditGuardResult.ALLOWED:
        raise HTTPException(status_code=501)
    raise HTTPException(status_code=403)
