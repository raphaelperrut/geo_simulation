"""Endpoints HTTP do contexto Projects (GEO-0204)."""

from datetime import UTC
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0204_endpoints_de_projeto import (
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from contexts.projects.adapters.persistence.project_repository import (
    ArchivedProjectError,
    ProjectRepository,
)
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Project, Scope
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)

router = APIRouter(prefix="/projects", tags=["projects"])
_uow = UnitOfWork(TransactionManager(ConnectionFactory(TenantResolver())))

Tenant = Annotated[str, Depends(get_tenant)]
AuthenticatedPrincipal = Annotated[Principal, Depends(get_principal)]


def _response(project: Project | None) -> ProjectResponse:
    if project is None:
        raise HTTPException(status_code=404)
    archived_at = project.archived_at
    return ProjectResponse(
        project_id=UUID(project.scope.project_id),
        name=project.name,
        archived_at=None if archived_at is None else archived_at.astimezone(UTC),
    )


@router.post("", status_code=201, response_model=ProjectResponse)
def create_project(
    payload: ProjectCreate, tenant: Tenant, principal: AuthenticatedPrincipal
) -> ProjectResponse:
    scope = Scope(tenant, principal.organization_id, str(uuid4()))
    with _uow.begin(tenant) as connection:
        return _response(ProjectRepository(connection).create(scope, payload.name))


@router.get("", response_model=list[ProjectResponse])
def list_projects(
    tenant: Tenant,
    principal: AuthenticatedPrincipal,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0, le=10_000)] = 0,
) -> list[ProjectResponse]:
    with _uow.begin(tenant) as connection:
        projects = ProjectRepository(connection).list_active(
            tenant, principal.organization_id, limit=limit, offset=offset
        )
        return [_response(project) for project in projects]


@router.get("/{project_id}", response_model=ProjectResponse)
def open_project(
    project_id: UUID, tenant: Tenant, principal: AuthenticatedPrincipal
) -> ProjectResponse:
    scope = Scope(tenant, principal.organization_id, str(project_id))
    with _uow.begin(tenant) as connection:
        return _response(ProjectRepository(connection).open(scope))


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: UUID, payload: ProjectUpdate, tenant: Tenant, principal: AuthenticatedPrincipal
) -> ProjectResponse:
    scope = Scope(tenant, principal.organization_id, str(project_id))
    try:
        with _uow.begin(tenant) as connection:
            return _response(ProjectRepository(connection).rename(scope, payload.name))
    except ArchivedProjectError:
        raise HTTPException(status_code=409) from None


@router.post("/{project_id}/archive", response_model=ProjectResponse)
def archive_project(
    project_id: UUID, tenant: Tenant, principal: AuthenticatedPrincipal
) -> ProjectResponse:
    scope = Scope(tenant, principal.organization_id, str(project_id))
    with _uow.begin(tenant) as connection:
        return _response(ProjectRepository(connection).archive(scope))
