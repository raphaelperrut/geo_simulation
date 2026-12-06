"""GEO-0901: parse an untrusted JSON edit plan into immutable domain objects.

Pure function, no I/O. Web → domain map (SelectionOutput, Portuguese keys, EPSG:4326 [lng, lat]):

- ``{"tipo": "retangulo", "vertices": [a, b]}``      → ``RectangleSelection(a, b)``
- ``{"tipo": "poligono", "vertices": [...]}``        → ``PolygonSelection(tuple(vertices))``
- ``{"tipo": "brush", "pontos": [...], "raio": int}`` → ``BrushStroke(tuple(pontos), raio)``
- ``add_selection`` / ``remove_selection`` (``selection``) → ``AddSelection`` / ``RemoveSelection``
- ``smooth`` (``radius``) → ``Smooth``; ``invert`` → ``Invert``; ``clear`` → ``Clear``

Every level requires an exact key set. Geometry is validated by the existing domain
constructors. Structural errors use constant messages that never echo the payload.
"""

from collections.abc import Mapping

from contexts.editing.domain.errors import EditingError
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAX_BRUSH_POINTS,
    MAX_POLYGON_VERTICES,
    BrushStroke,
    MapPoint,
    PolygonSelection,
    RectangleSelection,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import (
    MAX_PLAN_STEPS,
    AddSelection,
    Clear,
    EditPlan,
    Invert,
    MaskStep,
    RemoveSelection,
    Selection,
    Smooth,
)


class InvalidEditPlanPayloadError(EditingError):
    """The JSON edit plan has an invalid structure (constant message, no payload echo)."""


def _bad(message: str) -> InvalidEditPlanPayloadError:
    # Raised outside any except block, so no payload value is chained.
    return InvalidEditPlanPayloadError(message)


def _exact_keys(value: object, expected: frozenset[str], message: str) -> Mapping[str, object]:
    if type(value) is not dict:
        raise _bad(message)
    if not all(type(key) is str for key in value) or set(value) != expected:
        raise _bad(message)
    return value


def _strict_int(value: object, message: str) -> int:
    if type(value) is not int:
        raise _bad(message)
    return value


def _coordinate_list(value: object, minimum: int, maximum: int) -> tuple[MapPoint, ...]:
    if type(value) is not list:
        raise _bad("selection points must be a list")
    if not minimum <= len(value) <= maximum:
        raise _bad("selection point count is out of range")
    points: list[MapPoint] = []
    for item in value:
        if type(item) is not list or len(item) != 2:
            raise _bad("a point must be a list of [lng, lat]")
        lng, lat = item
        if type(lng) not in (int, float) or type(lat) not in (int, float):
            raise _bad("point coordinates must be numbers")
        points.append((lng, lat))  # finiteness and ranges are checked by the domain
    return tuple(points)


def _parse_selection(value: object) -> Selection:
    if type(value) is not dict:
        raise _bad("selection must be an object")
    kind = value.get("tipo")
    if kind == "retangulo" and type(kind) is str:
        data = _exact_keys(value, frozenset({"tipo", "vertices"}), "invalid rectangle selection")
        a, b = _coordinate_list(data["vertices"], 2, 2)
        return RectangleSelection(a, b)
    if kind == "poligono" and type(kind) is str:
        data = _exact_keys(value, frozenset({"tipo", "vertices"}), "invalid polygon selection")
        return PolygonSelection(_coordinate_list(data["vertices"], 3, MAX_POLYGON_VERTICES))
    if kind == "brush" and type(kind) is str:
        data = _exact_keys(value, frozenset({"tipo", "pontos", "raio"}), "invalid brush selection")
        radius = _strict_int(data["raio"], "brush radius must be an integer")
        return BrushStroke(_coordinate_list(data["pontos"], 1, MAX_BRUSH_POINTS), radius)
    raise _bad("unknown selection type")


def _parse_step(value: object) -> MaskStep:
    if type(value) is not dict:
        raise _bad("plan step must be an object")
    operation = value.get("operation")
    if type(operation) is not str:
        raise _bad("plan step has no valid operation")
    if operation == "add_selection" or operation == "remove_selection":
        data = _exact_keys(value, frozenset({"operation", "selection"}), "invalid selection step")
        selection = _parse_selection(data["selection"])
        return (
            AddSelection(selection) if operation == "add_selection" else RemoveSelection(selection)
        )
    if operation == "smooth":
        data = _exact_keys(value, frozenset({"operation", "radius"}), "invalid smooth step")
        return Smooth(_strict_int(data["radius"], "smooth radius must be an integer"))
    if operation == "invert":
        _exact_keys(value, frozenset({"operation"}), "invalid invert step")
        return Invert()
    if operation == "clear":
        _exact_keys(value, frozenset({"operation"}), "invalid clear step")
        return Clear()
    raise _bad("unknown plan operation")


def parse_edit_plan(payload: object) -> EditPlan:
    """Convert ``{"steps": [...]}`` into an immutable ``EditPlan`` without mutating the input."""
    data = _exact_keys(payload, frozenset({"steps"}), "edit plan must be an object with steps")
    steps = data["steps"]
    if type(steps) is not list:
        raise _bad("plan steps must be a list")
    if len(steps) > MAX_PLAN_STEPS:
        raise _bad("plan has too many steps")
    return EditPlan(tuple(_parse_step(step) for step in steps))
