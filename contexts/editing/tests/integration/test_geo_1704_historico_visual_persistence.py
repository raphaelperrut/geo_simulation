"""GEO-1704: remove layers from the visual history on real PostGIS, without DELETE."""

import json
from uuid import UUID, uuid4

import pytest

from contexts.editing.adapters.persistence.edit_operation_repository import input_hash
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import HistoryError
from contexts.editing.adapters.persistence.geo_1703_redo import redo_target
from contexts.editing.adapters.persistence.geo_1704_historico_visual import HistoryCommands
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    RevisionNotFoundError,
    RevisionVersionConflictError,
)
from contexts.editing.tests.integration import test_geo_1702_undo_persistence as base
from contexts.editing.tests.integration.test_geo_1702_undo_persistence import Stack, postgis

pytestmark = [pytest.mark.integration_database, pytest.mark.geo]


def _stack() -> Stack:
    stack = base._stack()
    c = stack.commands
    stack.commands = HistoryCommands(
        c.transactions, c.tenant_id, c.organization_id, c.actor_id, c.rollback
    )
    return stack


def _remove(stack: Stack, revision: UUID, command: UUID, version: int) -> dict[str, object]:
    assert isinstance(stack.commands, HistoryCommands)
    return stack.commands.remove(revision, command, version)


def _layers(stack: Stack) -> list[dict[str, object]]:
    with stack.commands.begin() as tx:
        return list(tx.snapshot(stack.session)["layers"])


def _states(stack: Stack) -> list[str]:
    return sorted(str(r[0]) for r in stack.overlays())


@postgis
def test_snapshot_has_engine_time_and_removed() -> None:
    stack = _stack()
    first = stack.append(1)
    stack.append(2)
    layers = _layers(stack)
    assert [layer["model_id"] for layer in layers] == ["m", "m"]
    assert all(layer["created_at"].tzinfo is not None for layer in layers)  # type: ignore[attr-defined]
    assert [layer["removed"] for layer in layers] == [False, False]
    _remove(stack, first, uuid4(), 3)
    assert [layer["removed"] for layer in _layers(stack)] == [True, False]


@postgis
def test_remove_top_withdraws_overlay_moves_pointer_and_blocks_redo() -> None:
    stack = _stack()
    first = stack.append(1)
    top = stack.append(2)
    result = _remove(stack, top, uuid4(), 3)
    assert result["action"] == "remove" and result["revision_id"] == str(top)
    assert result["active_revision_id"] == str(first) and result["version"] == 4
    assert _states(stack) == ["PUBLISHED", "WITHDRAWN"]
    assert stack.history.get_session(stack.session).active_revision_id == first
    assert len(stack.history.list_ordered(stack.session)) == 2  # no DELETE
    with stack.commands.begin() as tx:
        assert redo_target(tx, stack.session) is None
    event = json.loads(stack.events()[-1][1])
    assert event["event_type"] == "EditRevisionRemoved" and event["tenant_id"]
    assert stack.events()[-1][2] == input_hash(stack.events()[-1][1])


@postgis
def test_remove_middle_layer_keeps_order_of_the_others() -> None:
    stack = _stack()
    first = stack.append(1)
    middle = stack.append(2)
    top = stack.append(3)
    before = [(layer["revision_id"], layer["layer_order"]) for layer in _layers(stack)]
    assert [revision for revision, _ in before] == [first, middle, top]
    _remove(stack, middle, uuid4(), 4)
    layers = _layers(stack)
    assert [(layer["revision_id"], layer["layer_order"]) for layer in layers] == before
    assert [layer["removed"] for layer in layers] == [False, True, False]
    assert [layer["active"] for layer in layers] == [True, False, True]
    assert stack.history.get_session(stack.session).active_revision_id == top
    assert _states(stack) == ["PUBLISHED", "PUBLISHED", "WITHDRAWN"]


@postgis
def test_remove_already_undone_layer_only_marks_removed() -> None:
    stack = _stack()
    stack.append(1)
    top = stack.append(2)
    stack.commands.undo(stack.session, uuid4(), 3)
    result = _remove(stack, top, uuid4(), 4)
    assert result["version"] == 4 and result["revision_id"] == str(top)
    assert [layer["removed"] for layer in _layers(stack)] == [False, True]
    assert _states(stack) == ["PUBLISHED", "WITHDRAWN"]
    with stack.commands.begin() as tx:
        assert redo_target(tx, stack.session) is None


@postgis
def test_idempotency_conflict_reuse_and_double_remove() -> None:
    stack = _stack()
    first = stack.append(1)
    top = stack.append(2)
    command = uuid4()
    result = _remove(stack, top, command, 3)
    assert _remove(stack, top, command, 3) == result
    assert len(stack.events()) == 1
    with pytest.raises(CommandReusedError):
        _remove(stack, first, command, 4)
    with pytest.raises(CommandReusedError):
        stack.commands.undo(stack.session, command, 4)
    with pytest.raises(RevisionVersionConflictError):
        _remove(stack, first, uuid4(), 1)
    with pytest.raises(HistoryError):
        _remove(stack, top, uuid4(), 4)
    assert len(stack.events()) == 1


@postgis
def test_tenant_isolation() -> None:
    a, b = _stack(), _stack()
    a.append(1)
    foreign = b.append(1)
    with pytest.raises(RevisionNotFoundError):
        _remove(a, foreign, uuid4(), 2)
    assert b.overlays()[0][0] == "PUBLISHED" and not b.events()
    command = uuid4()
    _remove(b, foreign, command, 2)
    assert _remove(a, a.history.list_ordered(a.session)[0].revision_id, command, 2)[
        "session_id"
    ] == str(a.session)
