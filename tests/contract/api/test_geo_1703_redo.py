"""Offline contract checks for the redo command."""

import json
import json as _json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from apps.api.main import app
from apps.api.routes.geo_1702_undo import Command, SessionResponse, read_session
from apps.api.routes.geo_1703_redo import RedoResponse
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands

pytestmark = pytest.mark.contract_api


def test_redo_route_is_in_the_snapshot() -> None:
    spec = app.openapi()
    assert spec == json.loads(Path("openapi.json").read_text())
    path = spec["paths"]["/api/v1/edit-sessions/{id}/redo"]
    assert set(path) == {"post"}
    assert "RedoResponse" in spec["components"]["schemas"]


def test_redo_body_is_strict_and_response_has_no_tenant() -> None:
    body = {"command_id": uuid4(), "expected_version": 3}
    assert Command.model_validate(body).expected_version == 3
    for bad in ({"expected_version": 0}, {"expected_version": "3"}, {"command_id": "x"}):
        with pytest.raises(ValidationError):
            Command.model_validate(body | bad)
    with pytest.raises(ValidationError):
        Command.model_validate(body | {"tenant_id": "local"})
    assert "tenant_id" not in RedoResponse.model_fields
    with pytest.raises(ValidationError):
        RedoResponse.model_validate(
            {
                "session_id": uuid4(),
                "revision_id": None,
                "active_revision_id": None,
                "version": 1,
                "action": "undo",
            }
        )


def _snapshot(events: list[tuple[str, str]]) -> SessionResponse:
    transactions = MagicMock()
    db = transactions.transaction.return_value.__enter__.return_value
    commands = EditCommands(transactions, uuid4(), uuid4(), "local", MagicMock())
    project, session, first, top = (uuid4() for _ in range(4))
    tenant = str(commands.tenant_id)
    db.execute.return_value.fetchone.side_effect = [(1,), (session,), (session, tenant, 7, top)]
    layers: list[tuple[object, ...]] = [
        (
            rid,
            tenant,
            session,
            None,
            order,
            True,
            "model",
            {},
            "base",
            str(uuid4()),
            None,
            datetime.now(UTC),
        )
        for order, rid in enumerate((first, top), 1)
    ]
    redo_rows = [(kind, _json.dumps({"revision_id": str(top)})) for kind, _ in events]
    db.execute.return_value.fetchall.side_effect = [layers, [], [], redo_rows]
    return SessionResponse.model_validate(read_session(project, commands, "local"))


def test_session_exposes_redo_available_from_the_same_replay() -> None:
    assert _snapshot([("EditRevisionUndone", "")]).redo_available is True
    assert (
        _snapshot([("EditRevisionUndone", ""), ("EditRevisionRedone", "")]).redo_available is False
    )
    assert _snapshot([]).redo_available is False
    assert "redo_available" in SessionResponse.model_fields
