"""GEO-1704: remove a layer from the visual history. Never deletes rows (runtime has no DELETE)."""

from uuid import UUID

from contexts.editing.adapters.persistence import geo_1701_pilha_de_historico as history
from contexts.editing.adapters.persistence.geo_1702_undo import Result
from contexts.editing.adapters.persistence.geo_1703_redo import RedoCommands
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    RevisionVersionConflictError,
)


class HistoryCommands(RedoCommands):
    def remove(self, revision_id: UUID, command_id: UUID, expected_version: int) -> Result:
        """Deactivate (if needed), withdraw the overlay and record EditRevisionRemoved."""
        with self.begin() as tx:
            if tx.receipt(command_id):
                if tx.result["action"] != "remove" or tx.result["revision_id"] != str(revision_id):
                    raise CommandReusedError()
                return tx.result
            tx.locate(revision_id)  # tenant/org scoped: 404 for foreign or unknown revisions
            if tx.version != expected_version:
                raise RevisionVersionConflictError()
            already = tx.db.execute(
                "SELECT 1 FROM editing_outbox o JOIN edit_job j USING (edit_job_id) "
                "WHERE j.tenant_id=%s AND j.organization_id=%s AND j.edit_session_id=%s "
                "AND o.event_type='EditRevisionRemoved' "
                "AND o.payload::jsonb->>'revision_id'=%s",
                (
                    tx.commands.tenant_id,
                    tx.commands.organization_id,
                    str(tx.revision.session_id),
                    str(revision_id),
                ),
            ).fetchone()
            if already:
                raise history.InvalidTransitionError("Revision already removed")
            if tx.revision.active:  # an undone layer is already inactive and withdrawn
                tx.history.set_active(
                    tx.revision.session_id, revision_id, active=False, expected_version=tx.version
                )
                if tx.overlay_id:
                    tx.unpublish(tx.overlay_id)
            tx.write(command_id, "remove", "EditRevisionRemoved", 1, None)
            return tx.result


__all__ = ["HistoryCommands"]
