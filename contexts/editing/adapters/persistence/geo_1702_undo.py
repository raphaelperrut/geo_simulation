"""Session-serialized history commands. The outbox is also the durable command receipt."""

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid5

from contexts.editing.adapters.persistence import geo_1701_pilha_de_historico as history
from contexts.editing.adapters.persistence.edit_operation_repository import (
    OutboxIntegrityError,
    input_hash,
)
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    DecisionAction,
    EditRevision,
    OutboxEvent,
    OverlayRollback,
    PreviewDecisionService,
    RevisionNotFoundError,
    RevisionStatus,
    RevisionVersionConflictError,
)

type Result = dict[str, Any]
type Withdrawal = Callable[[Any, UUID], OverlayRollback]


class ProjectAccessDenied(Exception):
    """The authenticated scope does not own this project."""


@dataclass(frozen=True)
class EditCommands:
    transactions: history.Transactions
    tenant_id: UUID
    organization_id: UUID
    actor_id: str
    rollback: Withdrawal

    @contextmanager
    def begin(self) -> Iterator["DecisionTransaction"]:
        with self.transactions.transaction("local") as db:
            yield DecisionTransaction(db, self)

    def project_session(
        self,
        project_id: UUID,
        local_scope: str,
        *,
        create: bool = False,
        organization_id: str | None = None,
        enrich: Callable[["DecisionTransaction", Result], None] | None = None,
    ) -> Result | None:
        """Prefer the project's latest job history. An empty session has no edit_job yet."""
        with self.begin() as tx:
            if not create:
                tx.db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            project = tx.db.execute(
                "SELECT 1 FROM project WHERE project_id=%s AND tenant_id=%s "
                "AND organization_id=%s AND archived_at IS NULL",
                (
                    project_id,
                    local_scope,
                    organization_id if organization_id is not None else local_scope,
                ),
            ).fetchone()
            if not project:
                raise ProjectAccessDenied()
            row = tx.db.execute(
                "SELECT s.session_id FROM edit_session s JOIN edit_job j "
                "ON j.edit_session_id=s.session_id::text WHERE s.tenant_id=%s "
                "AND j.tenant_id=%s AND j.organization_id=%s AND j.project_id=%s "
                "ORDER BY s.updated_at DESC, s.session_id LIMIT 1",
                (tx.tenant, self.tenant_id, self.organization_id, project_id),
            ).fetchone()
            if row:
                return self._enriched(tx, row[0], enrich)
            # Stable per project so concurrent first loads cannot create duplicate histories.
            empty_id = uuid5(self.tenant_id, f"edit-session:{self.organization_id}:{project_id}")
            if create:
                tx.db.execute(
                    "INSERT INTO edit_session(session_id,tenant_id) VALUES (%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (empty_id, tx.tenant),
                )
            try:
                return self._enriched(tx, empty_id, enrich)
            except history.SessionNotFoundError:
                if create:
                    raise
                return None

    @staticmethod
    def _enriched(
        tx: "DecisionTransaction",
        session_id: UUID,
        enrich: Callable[["DecisionTransaction", Result], None] | None,
    ) -> Result:
        snapshot = tx.snapshot(session_id)
        if enrich:
            enrich(tx, snapshot)
        return snapshot

    def decide(
        self, revision_id: UUID, action: DecisionAction, command_id: UUID, expected_version: int
    ) -> Result:
        with self.begin() as tx:
            PreviewDecisionService(tx, tx).decide(action, revision_id, command_id, expected_version)
            return tx.result

    def undo(self, session_id: UUID, command_id: UUID, expected_version: int) -> Result:
        with self.begin() as tx:
            if tx.receipt(command_id):
                if tx.result["action"] != "undo" or tx.result["session_id"] != str(session_id):
                    raise CommandReusedError()
                return tx.result
            version, top = tx.lock(session_id)
            if version != expected_version:
                raise RevisionVersionConflictError()
            if top is None:
                return {
                    "session_id": str(session_id),
                    "version": version,
                    "action": "undo",
                    "revision_id": None,
                    "active_revision_id": None,
                }
            tx.load(session_id, top)
            tx.history.set_active(session_id, top, active=False, expected_version=version)
            if tx.overlay_id:
                tx.unpublish(tx.overlay_id)
            tx.write(command_id, "undo", "EditRevisionUndone", 1, None)
            return tx.result


class DecisionTransaction:
    """Bind the preview service and all history operations to one outer transaction."""

    def __init__(self, db: history.Connection, commands: EditCommands) -> None:
        self.db = db
        self.commands = commands
        self.tenant = str(commands.tenant_id)
        self.history = history.EditHistoryRepository(self, tenant_id=self.tenant)
        self.result: Result = {}
        self.revision: history.EditRevision
        self.event: OutboxEvent

    def transaction(self, tenant: str) -> nullcontext[history.Connection]:
        return nullcontext(self.db)

    def begin(self) -> nullcontext["DecisionTransaction"]:
        return nullcontext(self)

    def snapshot(self, session_id: UUID) -> Result:
        session = self.history.get_session(session_id)
        layers = self.history.list_ordered(session_id)
        accepted = self.db.execute(
            "SELECT o.payload::jsonb->>'revision_id' FROM editing_outbox o "
            "JOIN edit_job j USING (edit_job_id) WHERE j.tenant_id=%s "
            "AND j.organization_id=%s AND j.edit_session_id=%s "
            "AND o.event_type='EditRevisionAccepted'",
            (self.commands.tenant_id, self.commands.organization_id, str(session_id)),
        ).fetchall()
        accepted_ids = {row[0] for row in accepted}
        removed = self.db.execute(
            "SELECT o.payload::jsonb->>'revision_id' FROM editing_outbox o "
            "JOIN edit_job j USING (edit_job_id) WHERE j.tenant_id=%s "
            "AND j.organization_id=%s AND j.edit_session_id=%s "
            "AND o.event_type='EditRevisionRemoved'",
            (self.commands.tenant_id, self.commands.organization_id, str(session_id)),
        ).fetchall()
        removed_ids = {row[0] for row in removed}
        return {
            "session_id": session.session_id,
            "version": session.version,
            "active_revision_id": session.active_revision_id,
            "layers": [
                {
                    "revision_id": r.revision_id,
                    "layer_order": r.layer_order,
                    "model_id": r.model_id,
                    "created_at": r.created_at,
                    "removed": str(r.revision_id) in removed_ids,
                    "active": r.active,
                    "accepted": str(r.revision_id) in accepted_ids,
                    "before_ref": r.before_ref,
                    "after_ref": r.after_ref,
                    "overlay_id": self.overlay_reference(r),
                }
                for r in layers
            ],
        }

    def accepted_layers(self, snapshot: Result) -> Iterator[Result]:
        """Resolve parent chains in the same repeatable read as the decisions."""
        revisions = {r.revision_id: r for r in self.history.list_ordered(snapshot["session_id"])}
        for item in snapshot["layers"]:
            if not item["active"] or not item["accepted"] or item["removed"]:
                continue
            revision = revisions[item["revision_id"]]
            parent = revision.parent_revision_id
            lineage: list[UUID] = []
            while parent is not None:
                if len(lineage) >= len(revisions):
                    raise history.InvalidTransitionError("Cyclic revision history")
                lineage.append(parent)
                parent = revisions[parent].parent_revision_id
            yield dict(
                item,
                params=revision.params,
                mask_ref=revision.mask_ref,
                parent_revision_id=revision.parent_revision_id,
                lineage=lineage[::-1],
            )

    def lock(self, session_id: UUID) -> tuple[int, UUID | None]:
        row = self.db.execute(
            "SELECT version, active_revision_id FROM edit_session "
            "WHERE tenant_id=%s AND session_id=%s FOR UPDATE",
            (self.tenant, session_id),
        ).fetchone()
        if not row:
            raise history.SessionNotFoundError()
        jobs = self.db.execute(
            "SELECT edit_job_id, project_id FROM edit_job WHERE tenant_id=%s "
            "AND organization_id=%s AND edit_session_id=%s ORDER BY updated_at DESC, edit_job_id",
            (self.commands.tenant_id, self.commands.organization_id, str(session_id)),
        ).fetchall()
        if not jobs or len({j[1] for j in jobs}) != 1:
            raise history.SessionNotFoundError()
        self.job_id, self.project_id = jobs[0]
        self.version = row[0]
        return row[0], row[1]

    def load(self, session_id: UUID, revision_id: UUID) -> None:
        self.revision = self.history.get_revision(session_id, revision_id)
        self.overlay_id = self.overlay_reference(self.revision)

    @staticmethod
    def overlay_reference(revision: history.EditRevision) -> str | None:
        raw = revision.params.get("overlay_id")
        try:
            return str(UUID(str(raw if raw is not None else revision.after_ref)))
        except ValueError as exc:
            if raw is not None:
                raise history.InvalidTransitionError("Invalid overlay reference") from exc
            return None  # A storage URI alone does not identify a publication.

    def locate(self, revision_id: UUID) -> None:
        row = self.db.execute(
            "SELECT session_id FROM edit_revision WHERE tenant_id=%s AND revision_id=%s",
            (self.tenant, revision_id),
        ).fetchone()
        if not row:
            raise RevisionNotFoundError()
        self.lock(row[0])
        self.load(row[0], revision_id)

    def unpublish(self, overlay_id: str) -> None:
        self.commands.rollback(self.db, self.project_id).unpublish(overlay_id)

    def get(self, revision_id: UUID) -> EditRevision:
        if self.result:
            data = self.result
            child = str(revision_id) == data["created_revision_id"]
            parent = data["revision_id"] if child else data["parent_revision_id"]
            return EditRevision(
                revision_id,
                UUID(data["session_id"]),
                RevisionStatus.DRAFT if child else RevisionStatus(data["status"]),
                1 if child else data["version"],
                data["content_hash"],
                UUID(parent) if parent else None,
                None if child else data["overlay_id"],
            )
        self.locate(revision_id)
        r = self.revision
        status = RevisionStatus.DRAFT if r.active else RevisionStatus.DISCARDED
        accepted = self.db.execute(
            "SELECT 1 FROM editing_outbox o JOIN edit_job j USING (edit_job_id) "
            "WHERE j.tenant_id=%s AND j.edit_session_id=%s AND o.event_type='EditRevisionAccepted' "
            "AND o.payload::jsonb->>'revision_id'=%s",
            (self.commands.tenant_id, str(r.session_id), str(revision_id)),
        ).fetchone()
        if accepted:
            status = RevisionStatus.ACCEPTED
        return EditRevision(
            revision_id,
            r.session_id,
            status,
            self.version,
            input_hash(r.after_ref),
            r.parent_revision_id,
            self.overlay_id,
        )

    def save(self, revision: EditRevision) -> None:
        r = self.revision
        if revision.status == RevisionStatus.DRAFT:
            self.history.redo_one(
                r.session_id,
                r.revision_id,
                expected_version=self.version,
                new_revision_id=revision.revision_id,
                model_id=r.model_id,
                params=r.params,
                before_ref=r.before_ref,
                after_ref=r.after_ref,
                mask_ref=r.mask_ref,
            )
        elif revision.status == RevisionStatus.DISCARDED:
            self.history.set_active(
                r.session_id, r.revision_id, active=False, expected_version=self.version
            )
        elif revision.status == RevisionStatus.ACCEPTED:
            self.history.advance_version(r.session_id, self.version)
        self.status = revision.status

    def count_children(self, revision_id: UUID) -> int:
        if self.result:
            return int(self.result["variation_count"])
        return int(
            self.db.execute(
                "SELECT count(*) FROM edit_revision WHERE tenant_id=%s AND parent_revision_id=%s "
                "AND layer_order=%s",
                (self.tenant, revision_id, self.revision.layer_order),
            ).fetchone()[0]
        )

    def append_outbox(self, event: OutboxEvent) -> None:
        self.event = event

    def event_id(self, command_id: UUID) -> UUID:
        return uuid5(self.commands.tenant_id, f"editing:{command_id}")

    def receipt(self, command_id: UUID) -> bool:
        event_id = self.event_id(command_id)
        # Serialize concurrent retries even when they target different sessions.
        self.db.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (str(event_id),))
        row = self.db.execute(
            "SELECT payload,input_hash,organization_id FROM editing_outbox "
            "JOIN edit_job USING (edit_job_id) "
            "WHERE event_id=%s AND tenant_id=%s",
            (event_id, self.commands.tenant_id),
        ).fetchone()
        if not row:
            return False
        if input_hash(row[0]) != row[1]:
            raise OutboxIntegrityError()
        data = json.loads(row[0])
        if row[2] != self.commands.organization_id or data["actor_id"] != self.commands.actor_id:
            raise CommandReusedError()
        self.result = data["result"]
        return True

    def recorded(self, command_id: UUID) -> tuple[UUID, DecisionAction, UUID | None] | None:
        if not self.receipt(command_id):
            return None
        if self.result["action"] in ("undo", "redo", "remove"):
            raise CommandReusedError()
        child = self.result["created_revision_id"]
        return (
            UUID(self.result["revision_id"]),
            DecisionAction(self.result["action"]),
            UUID(child) if child else None,
        )

    def record(
        self, command_id: UUID, revision_id: UUID, action: DecisionAction, created: UUID | None
    ) -> None:
        self.write(
            command_id, action.value, self.event.event_type, self.event.event_version, created
        )

    def write(
        self,
        command_id: UUID,
        action: str,
        event_type: str,
        event_version: int,
        created: UUID | None,
    ) -> None:
        r = self.revision
        session = self.history.get_session(r.session_id)
        result = dict(
            session_id=str(r.session_id),
            revision_id=str(r.revision_id),
            action=action,
            version=session.version,
            active_revision_id=str(session.active_revision_id)
            if session.active_revision_id
            else None,
        )
        if action not in ("undo", "redo", "remove"):
            result.update(
                status=self.status.value,
                created_revision_id=str(created) if created else None,
                parent_revision_id=str(r.parent_revision_id) if r.parent_revision_id else None,
                overlay_id=self.overlay_id,
                content_hash=input_hash(r.after_ref),
                variation_count=self.count_children(r.revision_id),
            )
        payload = json.dumps(
            dict(
                tenant_id=self.tenant,
                actor_id=self.commands.actor_id,
                command_id=str(command_id),
                revision_id=str(r.revision_id),
                action=action,
                event_type=event_type,
                event_version=event_version,
                before_ref=r.before_ref,
                after_ref=r.after_ref,
                mask_ref=r.mask_ref,
                result=result,
            ),
            sort_keys=True,
            separators=(",", ":"),
        )
        self.db.execute(
            "INSERT INTO editing_outbox (event_id,edit_job_id,event_type,payload,input_hash) "
            "VALUES (%s,%s,%s,%s,%s)",
            (self.event_id(command_id), self.job_id, event_type, payload, input_hash(payload)),
        )
        self.result = result
