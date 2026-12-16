"""Authenticated redo command for the layered history."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends

from apps.api.routes.geo_1702_undo import Command, HistoryResponse, _errors, get_commands
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands, Result
from contexts.editing.adapters.persistence.geo_1703_redo import RedoCommands

router = APIRouter(tags=["edit-history"])


class RedoResponse(HistoryResponse):
    action: Literal["redo"]


def get_redo_commands(commands: Annotated[EditCommands, Depends(get_commands)]) -> RedoCommands:
    return RedoCommands(
        commands.transactions,
        commands.tenant_id,
        commands.organization_id,
        commands.actor_id,
        commands.rollback,
    )


@router.post("/edit-sessions/{id}/redo", response_model=RedoResponse)
def redo(
    id: UUID, body: Command, commands: Annotated[RedoCommands, Depends(get_redo_commands)]
) -> Result:
    with _errors():
        return commands.redo(id, body.command_id, body.expected_version)
