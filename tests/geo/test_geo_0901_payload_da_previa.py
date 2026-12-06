"""GEO-0901 batch 5c-1: preview payload parser."""

import copy
import dataclasses
from typing import Any

import pytest

from contexts.editing.application.geo_0901_plano_de_edicao_json import (
    InvalidEditPlanPayloadError,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import AddSelection, EditPlan
from workers.pipeline.geo_0901_payload_da_previa import PreviewRequest, parse_preview_payload

PROJECT = "123e4567-e89b-42d3-a456-426614174000"


def valid() -> dict[str, Any]:
    return {
        "cache_tenant": "tenant-1",
        "project_id": PROJECT,
        "source_id": "src.A_1",
        "bbox": [-46.7, -23.6, -46.6, -23.5],
        "zoom": 15,
        "edit_plan": {
            "steps": [
                {
                    "operation": "add_selection",
                    "selection": {
                        "tipo": "retangulo",
                        "vertices": [[-46.69, -23.59], [-46.65, -23.55]],
                    },
                },
                {"operation": "invert"},
            ]
        },
    }


def with_(**changes: Any) -> dict[str, Any]:
    data = valid()
    data.update(changes)
    return data


def test_valid_payload_is_immutable_and_not_mutating() -> None:
    data = valid()
    before = copy.deepcopy(data)
    request = parse_preview_payload(data)
    assert data == before
    assert isinstance(request, PreviewRequest)
    assert request.bbox == (-46.7, -23.6, -46.6, -23.5)
    assert type(request.bbox) is tuple and all(type(v) is float for v in request.bbox)
    assert request.zoom == 15 and request.project_id == PROJECT
    assert isinstance(request.edit_plan, EditPlan)
    assert isinstance(request.edit_plan.steps[0], AddSelection)
    with pytest.raises(dataclasses.FrozenInstanceError):
        request.zoom = 3  # type: ignore[misc]


@pytest.mark.parametrize("zoom", [0, 22])
def test_zoom_bounds_ok(zoom: int) -> None:
    assert parse_preview_payload(with_(zoom=zoom)).zoom == zoom


@pytest.mark.parametrize("zoom", [23, -1, True, False, 1.0, "5", None])
def test_invalid_zoom(zoom: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(zoom=zoom))


@pytest.mark.parametrize(
    "bbox",
    [
        [-46.6, -23.6, -46.7, -23.5],
        [-46.7, -23.5, -46.6, -23.6],
        [-46.7, -23.6, -46.7, -23.5],
        [float("nan"), -23.6, -46.6, -23.5],
        [-46.7, -23.6, float("inf"), -23.5],
        [-46.7, float("-inf"), -46.6, -23.5],
        [-46.7, -23.6, -46.6],
        [-46.7, -23.6, -46.6, -23.5, 0],
        [True, -23.6, -46.6, -23.5],
        ["-46.7", -23.6, -46.6, -23.5],
        (-46.7, -23.6, -46.6, -23.5),
        "bbox",
        None,
    ],
)
def test_invalid_bbox(bbox: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(bbox=bbox))


def test_extra_and_missing_top_keys() -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload({**valid(), "extra": 1})
    data = valid()
    del data["source_id"]
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(data)
    bads: list[Any] = [None, [], "x"]
    for bad in bads:
        with pytest.raises(InvalidEditPlanPayloadError):
            parse_preview_payload(bad)


@pytest.mark.parametrize(
    "project_id",
    [
        "not-a-uuid",
        PROJECT.upper(),
        PROJECT.replace("-", ""),
        "{" + PROJECT + "}",
        "urn:uuid:" + PROJECT,
        PROJECT + "\n",
        "",
        123,
        None,
    ],
)
def test_invalid_project_id(project_id: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(project_id=project_id))


@pytest.mark.parametrize("field", ["cache_tenant", "source_id"])
@pytest.mark.parametrize(
    "value",
    ["", "a/b", "a b", "a\n", "é", "../x", "a..b", ".hidden", "x" * 129, 5, None, b"a"],
)
def test_invalid_ids(field: str, value: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(**{field: value}))


def test_id_max_length_ok() -> None:
    assert parse_preview_payload(with_(source_id="a" * 128)).source_id == "a" * 128


def test_edit_plan_errors_propagate() -> None:
    steps = [{"operation": "invert"}] * 257
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(edit_plan={"steps": steps}))
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(edit_plan={"steps": [], "x": 1}))
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_preview_payload(with_(edit_plan="plan"))


def test_error_message_never_echoes_payload() -> None:
    secret = "SEGREDO-123/../"
    cases = [
        with_(cache_tenant=secret),
        with_(source_id=secret),
        with_(project_id=secret),
        with_(bbox=[secret]),
        with_(zoom=secret),
        {**valid(), secret: 1},
        with_(edit_plan={"steps": [{"operation": secret}]}),
    ]
    for case in cases:
        with pytest.raises(InvalidEditPlanPayloadError) as info:
            parse_preview_payload(case)
        assert "SEGREDO" not in str(info.value)
        assert info.value.__cause__ is None
