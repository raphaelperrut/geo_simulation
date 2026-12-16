"""GEO-1604 (Editing): single-generation decision on an EditRevision.

Finite state machine ``draft -> accepted | discarded | variation_generated``. Every
transition is atomic (state + version + outbox event commit together or not at all),
idempotent (the same ``command_id`` replays the stored outcome) and versioned
(``expected_version`` is checked; a finalised revision rejects any other action).
"Generate variation" creates a NEW draft revision through the GEO-1601 MaskCompositor
and never mutates the original (hash and version stay intact). "Discard" marks the
revision ``discarded`` and asks the publication port to roll the published overlay
back; nothing is physically deleted. Projects only receives an opaque id, a snapshot
and the versioned event through the outbox.
"""

import hashlib
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any, Protocol
from uuid import UUID, uuid4

from contexts.editing.application.geo_1601_maskcompositor import GeoRaster, compose
from contexts.editing.domain.errors import EditingError
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask

EVENT_VERSION = 1


class RevisionStatus(StrEnum):
    DRAFT = "draft"
    ACCEPTED = "accepted"
    DISCARDED = "discarded"
    VARIATION_GENERATED = "variation_generated"


class DecisionAction(StrEnum):
    ACCEPT = "accept"
    DISCARD = "discard"
    GENERATE_VARIATION = "generate_variation"


_TARGET = {
    DecisionAction.ACCEPT: RevisionStatus.ACCEPTED,
    DecisionAction.DISCARD: RevisionStatus.DISCARDED,
    DecisionAction.GENERATE_VARIATION: RevisionStatus.VARIATION_GENERATED,
}
_EVENT = {
    DecisionAction.ACCEPT: "EditRevisionAccepted",
    DecisionAction.DISCARD: "EditRevisionDiscarded",
    DecisionAction.GENERATE_VARIATION: "EditRevisionVariationGenerated",
}


class RevisionDecisionError(EditingError):
    """Base error of the preview decision."""


class RevisionNotFoundError(RevisionDecisionError):
    """The revision does not exist."""


class RevisionAlreadyFinalizedError(RevisionDecisionError):
    """The revision is no longer a draft; no further action is allowed."""


class RevisionVersionConflictError(RevisionDecisionError):
    """``expected_version`` does not match the stored version."""


class CommandReusedError(RevisionDecisionError):
    """The command id was already used for a different revision or action."""


@dataclass(frozen=True, slots=True)
class EditRevision:
    revision_id: UUID
    session_id: UUID
    status: RevisionStatus
    version: int
    content_hash: str
    parent_revision_id: UUID | None = None
    overlay_id: str | None = None


@dataclass(frozen=True, slots=True)
class OutboxEvent:
    event_type: str
    event_version: int
    revision_id: UUID
    payload: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class DecisionResult:
    revision: EditRevision
    created: EditRevision | None
    replayed: bool
    variation_count: int


class DecisionTransaction(Protocol):
    """Everything written inside one transaction (editing_outbox included)."""

    def get(self, revision_id: UUID) -> EditRevision | None: ...
    def save(self, revision: EditRevision) -> None: ...
    def count_children(self, revision_id: UUID) -> int: ...
    def append_outbox(self, event: OutboxEvent) -> None: ...
    def recorded(self, command_id: UUID) -> tuple[UUID, DecisionAction, UUID | None] | None: ...
    def record(
        self, command_id: UUID, revision_id: UUID, action: DecisionAction, created: UUID | None
    ) -> None: ...


class DecisionUnitOfWork(Protocol):
    def begin(self) -> AbstractContextManager[DecisionTransaction]:
        """Commit on clean exit; roll everything back when an exception escapes."""
        ...


class OverlayRollback(Protocol):
    def unpublish(self, overlay_id: str) -> None:
        """Explicit rollback of the GEO-1603 published overlay (idempotent)."""
        ...


def raster_hash(raster: GeoRaster) -> str:
    return hashlib.sha256(raster.data.tobytes()).hexdigest()


def numeric_diff(before: GeoRaster, after: GeoRaster) -> dict[str, Any]:
    """Read-only before/after comparison (base vs published overlay)."""
    changed = int((before.data != after.data).any(axis=0).sum())
    return {
        "changed_pixels": changed,
        "total_pixels": before.width * before.height,
        "before_hash": raster_hash(before),
        "after_hash": raster_hash(after),
    }


class PreviewDecisionService:
    def __init__(
        self,
        uow: DecisionUnitOfWork,
        overlays: OverlayRollback,
        new_id: Callable[[], UUID] = uuid4,
    ) -> None:
        self._uow = uow
        self._overlays = overlays
        self._new_id = new_id

    def accept(self, revision_id: UUID, command_id: UUID, expected_version: int) -> DecisionResult:
        return self.decide(DecisionAction.ACCEPT, revision_id, command_id, expected_version)

    def discard(self, revision_id: UUID, command_id: UUID, expected_version: int) -> DecisionResult:
        return self.decide(DecisionAction.DISCARD, revision_id, command_id, expected_version)

    def generate_variation(
        self,
        revision_id: UUID,
        command_id: UUID,
        expected_version: int,
        original: GeoRaster,
        ai_output: GeoRaster,
        mask: Mask,
        feather_radius_px: int = 0,
    ) -> DecisionResult:
        # Pure composition first: a composition error leaves no state behind.
        composed = compose(original, ai_output, mask, feather_radius_px)
        return self.decide(
            DecisionAction.GENERATE_VARIATION,
            revision_id,
            command_id,
            expected_version,
            raster_hash(composed),
        )

    def decide(
        self,
        action: DecisionAction,
        revision_id: UUID,
        command_id: UUID,
        expected_version: int,
        variation_hash: str | None = None,
    ) -> DecisionResult:
        """A history-only redo retains the existing storage content reference."""
        with self._uow.begin() as tx:
            previous = tx.recorded(command_id)
            if previous is not None:
                return self._replay(tx, previous, revision_id, action)
            current = tx.get(revision_id)
            if current is None:
                raise RevisionNotFoundError("revision not found")
            if current.status is not RevisionStatus.DRAFT:
                raise RevisionAlreadyFinalizedError(f"revision is already {current.status.value}")
            if current.version != expected_version:
                raise RevisionVersionConflictError("stale expected_version")
            updated = replace(current, status=_TARGET[action], version=current.version + 1)
            created: EditRevision | None = None
            payload = [("revision_id", str(revision_id)), ("version", str(updated.version))]
            if action is DecisionAction.GENERATE_VARIATION:
                created = EditRevision(
                    self._new_id(),
                    current.session_id,
                    RevisionStatus.DRAFT,
                    1,
                    variation_hash or current.content_hash,
                    parent_revision_id=current.revision_id,
                    overlay_id=None,
                )
                tx.save(created)
                payload.append(("variation_revision_id", str(created.revision_id)))
            tx.save(updated)
            tx.append_outbox(
                OutboxEvent(_EVENT[action], EVENT_VERSION, revision_id, tuple(payload))
            )
            tx.record(
                command_id, revision_id, action, None if created is None else created.revision_id
            )
            if action is DecisionAction.DISCARD and current.overlay_id is not None:
                # Inside the transaction: a rollback failure aborts the whole decision.
                self._overlays.unpublish(current.overlay_id)
            return DecisionResult(updated, created, False, tx.count_children(revision_id))

    def _replay(
        self,
        tx: DecisionTransaction,
        previous: tuple[UUID, DecisionAction, UUID | None],
        revision_id: UUID,
        action: DecisionAction,
    ) -> DecisionResult:
        stored_revision, stored_action, created_id = previous
        if stored_revision != revision_id or stored_action is not action:
            raise CommandReusedError("command id reused for a different decision")
        revision = tx.get(revision_id)
        if revision is None:
            raise RevisionNotFoundError("revision not found")
        created = None if created_id is None else tx.get(created_id)
        return DecisionResult(revision, created, True, tx.count_children(revision_id))
