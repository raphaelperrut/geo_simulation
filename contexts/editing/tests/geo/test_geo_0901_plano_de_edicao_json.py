"""GEO-0901 batch 5c-1: JSON edit plan parser."""

import copy
from typing import Any

import pytest

from contexts.editing.application.geo_0901_plano_de_edicao_json import (
    InvalidEditPlanPayloadError,
    parse_edit_plan,
)
from contexts.editing.domain.errors import EditingError
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    BrushStroke,
    PolygonSelection,
    RectangleSelection,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import (
    AddSelection,
    Clear,
    Invert,
    RemoveSelection,
    Smooth,
)

RECT = {"tipo": "retangulo", "vertices": [[-46.7, -23.6], [-46.6, -23.5]]}
POLY = {"tipo": "poligono", "vertices": [[0, 0], [1, 0], [1, 1]]}
BRUSH = {"tipo": "brush", "pontos": [[-46.7, -23.6], [-46.6, -23.5]], "raio": 4}


def plan(*steps: Any) -> dict[str, Any]:
    return {"steps": list(steps)}


def test_rectangle() -> None:
    result = parse_edit_plan(plan({"operation": "add_selection", "selection": RECT}))
    assert result.steps == (AddSelection(RectangleSelection((-46.7, -23.6), (-46.6, -23.5))),)


def test_polygon() -> None:
    result = parse_edit_plan(plan({"operation": "add_selection", "selection": POLY}))
    assert result.steps == (AddSelection(PolygonSelection(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)))),)


def test_brush() -> None:
    result = parse_edit_plan(plan({"operation": "add_selection", "selection": BRUSH}))
    assert result.steps == (AddSelection(BrushStroke(((-46.7, -23.6), (-46.6, -23.5)), 4)),)


def test_add_and_remove_and_simple_steps() -> None:
    result = parse_edit_plan(
        plan(
            {"operation": "add_selection", "selection": RECT},
            {"operation": "remove_selection", "selection": BRUSH},
            {"operation": "smooth", "radius": 3},
            {"operation": "invert"},
            {"operation": "clear"},
        )
    )
    assert [type(s) for s in result.steps] == [
        AddSelection,
        RemoveSelection,
        Smooth,
        Invert,
        Clear,
    ]
    assert result.steps[2] == Smooth(3)


def test_empty_plan_and_input_not_mutated() -> None:
    assert parse_edit_plan({"steps": []}).steps == ()
    data = plan({"operation": "add_selection", "selection": POLY})
    before = copy.deepcopy(data)
    parse_edit_plan(data)
    assert data == before


@pytest.mark.parametrize(
    "payload",
    [
        {"steps": [], "extra": 1},
        plan({"operation": "invert", "extra": 1}),
        plan({"operation": "clear", "extra": 1}),
        plan({"operation": "smooth", "radius": 2, "extra": 1}),
        plan({"operation": "add_selection", "selection": RECT, "extra": 1}),
        plan({"operation": "add_selection", "selection": {**RECT, "extra": 1}}),
        plan({"operation": "add_selection", "selection": {**POLY, "extra": 1}}),
        plan({"operation": "add_selection", "selection": {**BRUSH, "extra": 1}}),
        plan({"operation": "smooth"}),
        {},
    ],
)
def test_extra_or_missing_keys(payload: dict[str, Any]) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_edit_plan(payload)


@pytest.mark.parametrize("operation", ["SMOOTH", "smooth ", "smo", "", "add", 5, None])
def test_unknown_operation(operation: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_edit_plan(plan({"operation": operation, "radius": 2}))


def test_dispatch_ignores_type_key() -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_edit_plan(plan({"type": "invert"}))


@pytest.mark.parametrize("kind", ["Retangulo", "circulo", "", None, 1])
def test_unknown_selection_type(kind: Any) -> None:
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_edit_plan(plan({"operation": "add_selection", "selection": {"tipo": kind}}))


@pytest.mark.parametrize(
    "selection",
    [
        {"tipo": "retangulo", "vertices": [[0, 0]]},
        {"tipo": "retangulo", "vertices": [[0, 0], [1, 1], [2, 2]]},
        {"tipo": "poligono", "vertices": [[0, 0], [1, 1]]},
        {"tipo": "poligono", "vertices": [[0, 0, 0], [1, 0], [1, 1]]},
        {"tipo": "poligono", "vertices": [[0, 0], [1, 0], ["1", 1]]},
        {"tipo": "poligono", "vertices": [[0, 0], [1, 0], [True, 1]]},
        {"tipo": "poligono", "vertices": [[0, 0], [1, 0], [1, float("nan")]]},
        {"tipo": "poligono", "vertices": "abc"},
        {"tipo": "brush", "pontos": [], "raio": 3},
        {"tipo": "poligono", "vertices": [[0.0, 0.0]] * 4097},
        {"tipo": "brush", "pontos": [[0.0, 0.0]] * 10001, "raio": 3},
    ],
)
def test_malformed_selection(selection: dict[str, Any]) -> None:
    with pytest.raises(EditingError):
        parse_edit_plan(plan({"operation": "add_selection", "selection": selection}))


@pytest.mark.parametrize("radius", [1.0, True, "5", None, 0, 257])
def test_brush_radius(radius: Any) -> None:
    with pytest.raises(EditingError):
        parse_edit_plan(
            plan({"operation": "add_selection", "selection": {**BRUSH, "raio": radius}})
        )


@pytest.mark.parametrize("radius", [1.0, True, "5", None, 0, 33])
def test_smooth_radius(radius: Any) -> None:
    with pytest.raises(EditingError):
        parse_edit_plan(plan({"operation": "smooth", "radius": radius}))


def test_too_many_steps_and_wrong_types() -> None:
    parse_edit_plan(plan(*[{"operation": "invert"}] * 256))
    with pytest.raises(InvalidEditPlanPayloadError):
        parse_edit_plan(plan(*[{"operation": "invert"}] * 257))
    bads: list[Any] = [None, [], "x", {"steps": "x"}, {"steps": (1,)}, plan("x"), plan(None)]
    for bad in bads:
        with pytest.raises(InvalidEditPlanPayloadError):
            parse_edit_plan(bad)


def test_error_message_never_echoes_payload() -> None:
    secret = "SEGREDO-123"
    cases: list[Any] = [
        plan({"operation": secret}),
        plan({"operation": "invert", secret: 1}),
        {"steps": [], secret: 1},
        plan({"operation": "add_selection", "selection": {"tipo": secret}}),
        plan({"operation": "add_selection", "selection": {**RECT, secret: 1}}),
        plan({"operation": "smooth", "radius": secret}),
        plan({"operation": "add_selection", "selection": {**BRUSH, "raio": secret}}),
        plan(
            {"operation": "add_selection", "selection": {"tipo": "poligono", "vertices": [secret]}}
        ),
    ]
    for case in cases:
        with pytest.raises(EditingError) as info:
            parse_edit_plan(case)
        assert secret not in str(info.value)
        assert info.value.__cause__ is None
