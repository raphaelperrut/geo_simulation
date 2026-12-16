"""GEO-1703: redo reactivates the undone revision on real PostGIS, without AI or new rows."""

from uuid import uuid4

import pytest

from contexts.editing.adapters.persistence.geo_1703_redo import RedoCommands, redo_target
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    DecisionAction,
    RevisionVersionConflictError,
)
from contexts.editing.tests.integration import test_geo_1702_undo_persistence as base
from contexts.editing.tests.integration.test_geo_1702_undo_persistence import (
    Stack,
    postgis,
)

pytestmark = [pytest.mark.integration_database, pytest.mark.geo]


def _stack() -> Stack:
    stack = base._stack()
    c = stack.commands
    stack.commands = RedoCommands(
        c.transactions, c.tenant_id, c.organization_id, c.actor_id, c.rollback
    )
    return stack


def _redo(stack: Stack, command: object, version: int) -> dict[str, object]:
    assert isinstance(stack.commands, RedoCommands)
    return stack.commands.redo(stack.session, command, version)  # type: ignore[arg-type]


def _counts(stack: Stack) -> tuple[int, int]:
    with stack.db.transaction("local") as db:
        revs = db.execute(
            "SELECT count(*) FROM edit_revision WHERE session_id=%s", (stack.session,)
        ).fetchall()
        jobs = db.execute(
            "SELECT count(*) FROM edit_job WHERE project_id=%s", (stack.project,)
        ).fetchall()
    return int(revs[0][0]), int(jobs[0][0])


def _shape(stack: Stack) -> tuple[list[tuple[object, ...]], list[object]]:
    return stack.overlays(), [
        (r.revision_id, r.layer_order) for r in stack.history.list_ordered(stack.session)
    ]


@postgis
def test_undo_then_redo_restores_overlay_order_and_creates_nothing() -> None:
    stack = _stack()
    stack.append(1)
    top = stack.append(2)
    before, counts = _shape(stack), _counts(stack)
    stack.commands.undo(stack.session, uuid4(), 3)
    assert [r[0] for r in stack.overlays()].count("WITHDRAWN") == 1
    result = _redo(stack, uuid4(), 4)
    assert result["revision_id"] == str(top) and result["active_revision_id"] == str(top)
    assert result["version"] == 5 and result["action"] == "redo"
    assert _shape(stack) == before and _counts(stack) == counts
    assert stack.history.get_session(stack.session).active_revision_id == top
    assert sorted(json_type(e) for e in stack.events()) == [
        "EditRevisionRedone",
        "EditRevisionUndone",
    ]


def json_type(event: tuple[object, str, str]) -> str:
    import json

    return str(json.loads(event[1])["event_type"])


@postgis
def test_redo_available_follows_undo_redo_and_empty_redo_keeps_active() -> None:
    stack = _stack()
    stack.append(1)
    top = stack.append(2)
    assert isinstance(stack.commands, RedoCommands)

    def available() -> object:
        with stack.commands.begin() as tx:
            return redo_target(tx, stack.session) is not None

    assert available() is False
    empty = _redo(stack, uuid4(), 3)
    assert empty["revision_id"] is None and empty["version"] == 3
    assert empty["active_revision_id"] == str(top)
    stack.commands.undo(stack.session, uuid4(), 3)
    assert available() is True
    _redo(stack, uuid4(), 4)
    assert available() is False


@postgis
def test_redo_invalid_after_new_decision_and_empty_redo() -> None:
    stack = _stack()
    first = stack.append(1)
    stack.append(2)
    assert _redo(stack, uuid4(), 3)["revision_id"] is None
    assert stack.history.get_session(stack.session).version == 3
    stack.commands.undo(stack.session, uuid4(), 3)
    stack.commands.decide(first, DecisionAction.ACCEPT, uuid4(), 4)
    events = len(stack.events())
    assert _redo(stack, uuid4(), 5)["revision_id"] is None
    assert stack.history.get_session(stack.session).version == 5 and len(stack.events()) == events


@postgis
def test_idempotency_conflict_and_reuse() -> None:
    stack = _stack()
    stack.append(1)
    stack.commands.undo(stack.session, uuid4(), 2)
    command = uuid4()
    result = _redo(stack, command, 3)
    assert _redo(stack, command, 3) == result
    assert stack.history.get_session(stack.session).version == 4 and len(stack.events()) == 2
    with pytest.raises(RevisionVersionConflictError):
        _redo(stack, uuid4(), 1)
    with pytest.raises(CommandReusedError):
        stack.commands.undo(stack.session, command, 4)
    undo_command = uuid4()
    stack.commands.undo(stack.session, undo_command, 4)
    with pytest.raises(CommandReusedError):
        _redo(stack, undo_command, 5)
    assert len(stack.events()) == 3


@postgis
def test_tenant_isolation() -> None:
    a, b = _stack(), _stack()
    a.append(1)
    b.append(1)
    a.commands.undo(a.session, uuid4(), 2)
    b.commands.undo(b.session, uuid4(), 2)
    command = uuid4()
    _redo(a, command, 3)
    assert _redo(b, command, 3)["session_id"] == str(b.session)
    with pytest.raises(Exception):  # noqa: B017 - foreign session must not resolve
        a.commands.redo(b.session, uuid4(), 4)  # type: ignore[attr-defined]
    assert b.overlays()[0][0] == "PUBLISHED"


@postgis
def test_consecutive_cycles_are_stable() -> None:
    stack = _stack()
    stack.append(1)
    top = stack.append(2)
    baseline = _shape(stack)
    version = 3
    for _ in range(2):
        undone = stack.commands.undo(stack.session, uuid4(), version)
        assert undone["revision_id"] == str(top)
        redone = _redo(stack, uuid4(), version + 1)
        assert redone["revision_id"] == str(top) and redone["version"] == version + 2
        assert _shape(stack) == baseline
        version += 2
