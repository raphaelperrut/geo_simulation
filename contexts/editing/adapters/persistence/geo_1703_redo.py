"""GEO-1703: redo by reactivation. Never creates a revision, a job or an AI call."""

import json
from typing import Any, Protocol, cast
from uuid import UUID

from contexts.editing.adapters.persistence import geo_1701_pilha_de_historico as history
from contexts.editing.adapters.persistence.geo_1702_undo import (
    DecisionTransaction,
    EditCommands,
    Result,
)
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    RevisionNotFoundError,
    RevisionVersionConflictError,
)


class OverlayRepublisher(Protocol):
    def republish(self, overlay_id: str) -> None:
        """WITHDRAWN -> PUBLISHED on the same row; LookupError when absent."""
        ...


COMMAND_EVENTS = (
    "EditRevisionUndone",
    "EditRevisionRedone",
    "EditRevisionAccepted",
    "EditRevisionDiscarded",
    "EditRevisionVariationGenerated",
    "EditRevisionRemoved",
)


def redo_target(tx: DecisionTransaction, session_id: UUID) -> UUID | None:
    """Replay this session's commands; only undo/redo keep the stack, any decision clears it."""
    rows = tx.db.execute(
        "SELECT o.event_type, o.payload FROM editing_outbox o JOIN edit_job j USING (edit_job_id) "
        "WHERE j.tenant_id=%s AND j.organization_id=%s AND j.edit_session_id=%s "
        "AND o.event_type = ANY(%s) ORDER BY o.created_at, o.event_id",
        (tx.commands.tenant_id, tx.commands.organization_id, str(session_id), list(COMMAND_EVENTS)),
    ).fetchall()
    stack: list[str] = []
    for event_type, payload in rows:
        if event_type == "EditRevisionUndone":
            stack.append(json.loads(payload)["revision_id"])
        elif event_type == "EditRevisionRedone":
            if stack:
                stack.pop()
        else:
            stack.clear()
    return UUID(stack[-1]) if stack else None


def _mark_redo(tx: DecisionTransaction, snapshot: Result) -> None:
    snapshot["redo_available"] = redo_target(tx, UUID(str(snapshot["session_id"]))) is not None


class RedoCommands(EditCommands):
    def session_with_redo(
        self, project_id: UUID, local_scope: str, *, create: bool = False
    ) -> Result | None:
        """Session snapshot whose redo_available comes from the same redo_target as the POST."""
        return self.project_session(project_id, local_scope, create=create, enrich=_mark_redo)

    def redo(self, session_id: UUID, command_id: UUID, expected_version: int) -> Result:
        with self.begin() as tx:
            if tx.receipt(command_id):
                if tx.result["action"] != "redo" or tx.result["session_id"] != str(session_id):
                    raise CommandReusedError()
                return tx.result
            version, active_revision_id = tx.lock(session_id)
            if version != expected_version:
                raise RevisionVersionConflictError()
            target = redo_target(tx, session_id)
            if target is None:
                return {
                    "session_id": str(session_id),
                    "version": version,
                    "action": "redo",
                    "revision_id": None,
                    "active_revision_id": str(active_revision_id) if active_revision_id else None,
                }
            tx.load(session_id, target)
            tx.history.set_active(session_id, target, active=True, expected_version=version)
            if tx.overlay_id:
                rollback = cast(Any, tx.commands.rollback(tx.db, tx.project_id))
                try:
                    cast(OverlayRepublisher, rollback).republish(tx.overlay_id)
                except LookupError as exc:
                    raise RevisionNotFoundError() from exc
            tx.write(command_id, "redo", "EditRevisionRedone", 1, None)
            return tx.result


__all__ = ["RedoCommands", "history", "redo_target"]
