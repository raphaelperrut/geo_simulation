"""Offline contract checks for the redo command."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from apps.api.main import app
from apps.api.routes.geo_1702_undo import Command
from apps.api.routes.geo_1703_redo import RedoResponse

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
