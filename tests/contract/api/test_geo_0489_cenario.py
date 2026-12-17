"""Offline scenario contract and history projection."""

import json
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from pydantic import TypeAdapter, ValidationError

from apps.api.main import app
from apps.api.routes.geo_0489_cenario import Identifier, ScenarioInput, _layers
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands
from contexts.projects.adapters.persistence.geo_0489_cenario import SnapshotTooLarge, canonical
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope

pytestmark = pytest.mark.contract_api


def test_scenario_openapi() -> None:
    spec = app.openapi()
    assert spec == json.loads(Path("openapi.json").read_text())
    ids: set[str] = set()
    for prefix in ("", "/v1", "/api/v1"):
        path = spec["paths"][prefix + "/projects/{project_id}/scenario"]
        assert set(path) == {"post", "get"}
        ids.update(op["operationId"] for op in path.values())
    assert len(ids) == 6
    assert set(spec["components"]["schemas"]["ScenarioInput"]["properties"]) == {"base_ref", "view"}


def test_only_bounded_references_and_view() -> None:
    base = dict(asset_id=str(uuid4()), bbox=[-2, -1, 1, 1], zoom=10, base_layer="geo-xyz")
    view = dict(center=[0, 0], rotation=0, zoom=10.5)
    body = {"base_ref": base, "view": view}
    ScenarioInput.model_validate(body)
    extra: Mapping[str, object]
    for extra in ({"layers": []}, {"tenant_id": "local"}, {"organization_id": "local"}):
        with pytest.raises(ValidationError):
            ScenarioInput.model_validate(body | extra)
    for bad in (
        {"asset_id": "x" * 20000},
        {"artifact_id": str(uuid4())},
        {"zoom": True},
        {"base_layer": "custom"},
        {"bbox": [1, 1, 0, 0]},
        {"pixels": "x"},
    ):
        with pytest.raises(ValidationError):
            ScenarioInput.model_validate(dict(body, base_ref=base | bad))
    change: Mapping[str, object]
    for change in ({"zoom": "5"}, {"center": [-181, 0]}, {"rotation": 181}, {"layers": []}):
        with pytest.raises(ValidationError):
            ScenarioInput.model_validate(dict(body, view=view | change))
    for value in (uuid4().hex, "bad", "{" + str(uuid4()) + "}"):
        with pytest.raises(ValidationError):
            TypeAdapter(Identifier).validate_python(value)
    with pytest.raises(SnapshotTooLarge):
        canonical({"params": "é" * 9000})
    assert canonical({"a": 1, "b": 2}) == canonical({"b": 2, "a": 1})


def test_snapshot_filters_and_preserves_lineage() -> None:
    transactions = MagicMock()
    db = transactions.transaction.return_value.__enter__.return_value
    commands = EditCommands(transactions, uuid4(), uuid4(), "actor", MagicMock())
    scope = Scope("local", "org", str(uuid4()))
    first, inactive, removed, pending, top = revisions = [uuid4() for _ in range(5)]
    session, overlay = uuid4(), uuid4()
    tenant = str(commands.tenant_id)
    rows = [
        (
            rid,
            tenant,
            session,
            revisions[i - 1] if i else None,
            i,
            rid != inactive,
            "model",
            {"overlay_id": str(overlay)} if i else {},
            "base",
            str(first),
            "mask",
            datetime.now(UTC),
        )
        for i, rid in enumerate(revisions)
    ]
    db.execute.return_value.fetchone.side_effect = [(1,), (session,), (session, tenant, 7, top)]
    db.execute.return_value.fetchall.side_effect = [
        rows,
        [(str(r),) for r in revisions if r != pending],
        [(str(removed),)],
        rows,
    ]
    layers = _layers(commands, scope)
    assert [r["revision_id"] for r in layers] == [str(first), str(top)]
    assert [r["overlay_id"] for r in layers] == [str(first), str(overlay)]
    assert layers[1]["lineage"] == list(map(str, revisions[:-1]))
    assert layers[1]["mask_ref"] == "mask"


def test_availability_is_live_and_scoped() -> None:
    from contexts.projects.adapters.persistence.geo_0489_cenario import ScenarioRepository

    db = MagicMock()
    tenant, project, overlay, other = (uuid4() for _ in range(4))
    repo = ScenarioRepository(db, Scope("local", "org", str(project)), tenant)
    payload = {
        "base_ref": {"asset_id": str(uuid4())},
        "layers": [{"overlay_id": str(overlay)}, {"overlay_id": str(other)}, {"overlay_id": None}],
    }
    db.execute.return_value.fetchone.side_effect = [
        ("project", None),
        (payload, 1, datetime.now(UTC), "stored"),
        (1,),
    ]
    db.execute.return_value.fetchall.return_value = [(overlay,)]
    result = repo.latest(lambda _: False)
    assert result and result["hash"] == "stored"
    assert [layer["available"] for layer in result["layers"]] == [True, False, False]
    assert db.execute.call_args.args[1] == (tenant, "org", project, [overlay, other])
