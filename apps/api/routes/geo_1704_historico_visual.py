"""Authenticated remove command for the visual history. Hiding is client-side only."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends

from apps.api.routes.geo_1702_undo import Command, HistoryResponse, _errors, get_commands
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands, Result
from contexts.editing.adapters.persistence.geo_1704_historico_visual import HistoryCommands

router = APIRouter(tags=["edit-history"])


class RemoveResponse(HistoryResponse):
    action: Literal["remove"]
    revision_id: UUID


def get_history_commands(
    commands: Annotated[EditCommands, Depends(get_commands)],
) -> HistoryCommands:
    return HistoryCommands(
        commands.transactions,
        commands.tenant_id,
        commands.organization_id,
        commands.actor_id,
        commands.rollback,
    )


@router.post("/edit-revisions/{id}/remove", response_model=RemoveResponse)
def remove(
    id: UUID, body: Command, commands: Annotated[HistoryCommands, Depends(get_history_commands)]
) -> Result:
    with _errors():
        return commands.remove(id, body.command_id, body.expected_version)
