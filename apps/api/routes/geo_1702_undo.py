"""Authenticated editing commands for the layered history."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.routes.geo_1603_publicar_overlay_tiles import local_tenant_id
from contexts.editing.adapters.persistence.edit_operation_repository import OutboxIntegrityError
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import (
    HistoryError,
    SessionNotFoundError,
)
from contexts.editing.adapters.persistence.geo_1702_undo import (
    EditCommands,
    ProjectAccessDenied,
    Result,
)
from contexts.editing.adapters.persistence.geo_1703_redo import RedoCommands
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    DecisionAction,
    RevisionDecisionError,
    RevisionNotFoundError,
    RevisionStatus,
)
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresOverlayRollback,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import (
    PublicationScope,
    PublicationUnavailableError,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    DatabaseError,
    TenantResolver,
    TransactionManager,
)

router = APIRouter(tags=["edit-history"])


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command_id: UUID
    expected_version: Annotated[int, Field(strict=True, gt=0)]


class Decision(Command):
    action: DecisionAction


class HistoryResponse(BaseModel):
    session_id: UUID
    revision_id: UUID | None
    active_revision_id: UUID | None
    version: int


class UndoResponse(HistoryResponse):
    action: Literal["undo"]


class DecisionResponse(HistoryResponse):
    action: DecisionAction
    revision_id: UUID
    status: RevisionStatus
    created_revision_id: UUID | None
    parent_revision_id: UUID | None
    overlay_id: UUID | None
    content_hash: str
    variation_count: int


def get_commands(
    request: Request,
    tenant: Annotated[str, Depends(get_tenant)],
    actor: Annotated[Principal, Depends(get_principal)],
) -> EditCommands:
    if request.query_params or any(
        key.replace("_", "-")
        in {
            "tenant",
            "tenant-id",
            "x-tenant",
            "x-tenant-id",
            "organization-id",
            "x-organization-id",
        }
        for key in request.headers
    ):
        raise HTTPException(422)
    return edit_commands(tenant, actor, local=getattr(request.state, "dev_local_auth", False))


def edit_commands(tenant: str, actor: Principal, *, local: bool) -> EditCommands:
    if local:
        tenant_id = local_tenant_id(tenant)
        organization_id = derive_uuid7("organization", actor.organization_id)
    else:
        try:
            tenant_id = UUID(tenant)
            organization_id = UUID(actor.organization_id)
        except ValueError:
            raise HTTPException(403) from None
    return EditCommands(
        TransactionManager(ConnectionFactory(TenantResolver())),
        tenant_id,
        organization_id,
        actor.principal_id,
        lambda db, project: PostgresOverlayRollback(
            db, PublicationScope(tenant_id, actor.organization_id, project, actor.principal_id)
        ),
    )


@contextmanager
def _errors() -> Iterator[None]:
    try:
        yield
    except ProjectAccessDenied as exc:
        raise HTTPException(403) from exc
    except (RevisionNotFoundError, SessionNotFoundError) as exc:
        raise HTTPException(404) from exc
    except (RevisionDecisionError, HistoryError, PublicationUnavailableError) as exc:
        raise HTTPException(409) from exc
    except (DatabaseError, OutboxIntegrityError) as exc:
        raise HTTPException(503) from exc


Commands = Annotated[EditCommands, Depends(get_commands)]


@router.post("/edit-revisions/{id}/decisions", response_model=DecisionResponse)
def decide(id: UUID, body: Decision, commands: Commands) -> Result:
    with _errors():
        return commands.decide(id, body.action, body.command_id, body.expected_version)


@router.post("/edit-sessions/{id}/undo", response_model=UndoResponse)
def undo(id: UUID, body: Command, commands: Commands) -> Result:
    with _errors():
        return commands.undo(id, body.command_id, body.expected_version)


class SessionLayer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision_id: UUID
    layer_order: int
    model_id: str
    created_at: AwareDatetime
    active: bool
    accepted: bool
    removed: bool
    overlay_id: UUID | None
    before_ref: str
    after_ref: str


class SessionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: UUID
    version: Annotated[int, Field(strict=True, gt=0)]
    active_revision_id: UUID | None
    layers: list[SessionLayer]
    redo_available: bool


def redo_view(commands: EditCommands) -> RedoCommands:
    return RedoCommands(
        commands.transactions,
        commands.tenant_id,
        commands.organization_id,
        commands.actor_id,
        commands.rollback,
    )


def local_scope(request: Request, tenant: Annotated[str, Depends(get_tenant)]) -> str:
    if not getattr(request.state, "dev_local_auth", False):
        raise HTTPException(403)
    return tenant


LocalScope = Annotated[str, Depends(local_scope)]
SESSION_PATH = "/projects/{project_id}/edit-session"


@router.get(SESSION_PATH, response_model=SessionResponse | None)
def read_session(project_id: UUID, commands: Commands, scope: LocalScope) -> Result | None:
    with _errors():
        return redo_view(commands).session_with_redo(project_id, scope)


@router.post(SESSION_PATH, response_model=SessionResponse)
def create_session(project_id: UUID, commands: Commands, scope: LocalScope) -> Result | None:
    with _errors():
        return redo_view(commands).session_with_redo(project_id, scope, create=True)
