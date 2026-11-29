"""Endpoints for scoped runs and their artifact references (GEO-0206)."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import JsonValue

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0206_runregistry_e_estrutura_de_artefatos import (
    ArtifactReferenceResponse,
    RunCreate,
    RunResponse,
)
from contexts.processing.adapters.persistence.geo_0206_runregistry_e_estrutura_de_artefatos import (
    RunRegistryRepository,
    RunScope,
    canonical_json,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)

router = APIRouter(prefix="/projects/{project_id}/runs", tags=["runs"])
_resolver = TenantResolver()
_uow = UnitOfWork(TransactionManager(ConnectionFactory(_resolver)))


def _scope(
    project_id: UUID,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> RunScope:
    try:
        _resolver.resolve(tenant)
    except ValueError:
        raise HTTPException(status_code=404) from None
    return RunScope(tenant, principal.organization_id, project_id)


Scope = Annotated[RunScope, Depends(_scope)]


@contextmanager
def _repository(scope: RunScope) -> Iterator[RunRegistryRepository]:
    with _uow.begin(scope.tenant_id) as connection:
        yield RunRegistryRepository(connection, scope)


@router.post("", status_code=201, response_model=RunResponse)
def create_run(payload: RunCreate, scope: Scope) -> RunResponse:
    with _repository(scope) as repository:
        run = repository.create_run(payload.workflow_name, payload.workflow_version, payload.inputs)
    if run is None:
        raise HTTPException(status_code=404)
    return RunResponse.model_validate(run)


@router.get("/{run_id}", response_model=RunResponse)
def get_run(run_id: UUID, scope: Scope) -> RunResponse:
    with _repository(scope) as repository:
        run = repository.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404)
    return RunResponse.model_validate(run)


@router.get("/{run_id}/artifacts", response_model=list[ArtifactReferenceResponse])
def list_artifacts(
    run_id: UUID,
    scope: Scope,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0, le=10_000)] = 0,
) -> list[ArtifactReferenceResponse]:
    with _repository(scope) as repository:
        artifacts = repository.list_artifacts(run_id, limit=limit, offset=offset)
    if artifacts is None:
        raise HTTPException(status_code=404)
    return [ArtifactReferenceResponse.model_validate(artifact) for artifact in artifacts]


@router.get("/{run_id}/artifacts/{artifact_id}/content", response_model=dict[str, JsonValue])
def get_content(run_id: UUID, artifact_id: UUID, scope: Scope) -> Response:
    with _repository(scope) as repository:
        content = repository.get_content(run_id, artifact_id)
    if content is None:
        raise HTTPException(status_code=404)
    return Response(canonical_json(content), media_type="application/json")
