"""Offline contract checks for the project history snapshot and commands."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException, Request
from pydantic import ValidationError

from apps.api.dependencies import Principal
from apps.api.main import app
from apps.api.routes.geo_1702_undo import (
    Command,
    Decision,
    SessionResponse,
    create_session,
    get_commands,
    local_scope,
    read_session,
)
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands

pytestmark = pytest.mark.contract_api


def test_snapshot_contract_and_read_only() -> None:
    spec = app.openapi()
    assert spec == json.loads(Path("openapi.json").read_text())
    path = spec["paths"]["/api/v1/projects/{project_id}/edit-session"]
    assert set(path) == {"get", "post"}
    assert "requestBody" not in path["get"]
    transactions = MagicMock()
    db = transactions.transaction.return_value.__enter__.return_value
    commands = EditCommands(transactions, uuid4(), uuid4(), "local", MagicMock())
    project, session, first, top, overlay = (uuid4() for _ in range(5))
    tenant = str(commands.tenant_id)
    now = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    db.execute.return_value.fetchone.side_effect = [(1,), (session,), (session, tenant, 7, top)]
    db.execute.return_value.fetchall.side_effect = [
        [
            (rid, tenant, session, None, order, True, "model", {}, "base", str(overlay), None, now)
            for order, rid in enumerate((first, top), 1)
        ],
        [(str(top),)],
        [(str(first),)],
        [],
    ]
    snapshot = SessionResponse.model_validate(read_session(project, commands, "local"))
    assert snapshot.version == 7 and snapshot.active_revision_id == top
    assert [layer.revision_id for layer in snapshot.layers] == [first, top]
    assert [layer.removed for layer in snapshot.layers] == [True, False]
    assert snapshot.layers[0].model_id == "model" and snapshot.layers[0].created_at == now
    assert '"created_at":"2026-01-02T03:04:05Z"' in snapshot.model_dump_json()
    assert snapshot.layers[1].accepted and snapshot.layers[1].overlay_id == overlay
    assert "tenant_id" not in snapshot.model_dump_json()
    queries = [call.args[0] for call in db.execute.call_args_list]
    assert "READ ONLY" in queries[0]
    assert all(query.startswith("SELECT") for query in queries[1:])
    assert any("ORDER BY layer_order, created_at, revision_id" in query for query in queries)
    with pytest.raises(ValidationError):
        SessionResponse.model_validate(snapshot.model_dump() | {"tenant_id": tenant})


def test_missing_session_requires_explicit_creation() -> None:
    transactions = MagicMock()
    db = transactions.transaction.return_value.__enter__.return_value
    commands = EditCommands(transactions, uuid4(), uuid4(), "local", MagicMock())
    project = uuid4()
    db.execute.return_value.fetchone.side_effect = [(1,), None, None]
    assert read_session(project, commands, "local") is None
    assert not any("INSERT" in call.args[0] for call in db.execute.call_args_list)
    db.execute.return_value.fetchone.side_effect = [
        (1,),
        None,
        (uuid4(), str(commands.tenant_id), 1, None),
    ]
    empty = SessionResponse.model_validate(create_session(project, commands, "local"))
    assert empty.version == 1 and empty.active_revision_id is None and not empty.layers
    assert (
        sum("INSERT INTO edit_session" in call.args[0] for call in db.execute.call_args_list) == 1
    )


def test_local_scope_only_and_project_binding() -> None:
    request = Request({"type": "http", "headers": [], "query_string": b""})
    with pytest.raises(HTTPException) as denied:
        local_scope(request, "local")
    assert denied.value.status_code == 403
    request.state.dev_local_auth = True
    assert local_scope(request, "local") == "local"
    request.scope["headers"] = [(b"x-tenant-id", b"local")]
    with pytest.raises(HTTPException) as injected:
        get_commands(request, "local", Principal("local", "local"))
    assert injected.value.status_code == 422
    transactions = MagicMock()
    db = transactions.transaction.return_value.__enter__.return_value
    db.execute.return_value.fetchone.return_value = None
    commands = EditCommands(transactions, uuid4(), uuid4(), "local", MagicMock())
    with pytest.raises(HTTPException) as foreign:
        read_session(uuid4(), commands, "local")
    assert foreign.value.status_code == 403


def test_strict_commands_and_runtime_grants() -> None:
    body = {"command_id": uuid4(), "expected_version": 7}
    for action in ("accept", "discard", "generate_variation"):
        assert Decision.model_validate(body | {"action": action}).action == action
    for invalid in (0, -1, "7", 1.0, True):
        with pytest.raises(ValidationError):
            Command.model_validate(body | {"expected_version": invalid})
    with pytest.raises(ValidationError):
        Decision.model_validate(body | {"action": "undo"})
    with pytest.raises(ValidationError):
        Command.model_validate(body | {"tenant_id": "local"})
    grants = next(Path("migrations/bootstrap").glob("*geo_1701*.sql")).read_text()
    permissions = re.findall(r"GRANT (.*?) ON TABLE .*? TO runtime_role;", grants, re.S)
    assert permissions and all(
        "DELETE" not in grant and "ALL" not in grant for grant in permissions
    )
