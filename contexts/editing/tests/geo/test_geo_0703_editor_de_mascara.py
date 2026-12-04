"""Numeric vectors and boundaries for the GEO-0703 backend."""

import ast
import json
import tracemalloc
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any, cast

import pytest

from contexts.editing.application.geo_0703_editor_de_mascara import (
    add,
    apply_plan,
    clear,
    invert,
    remove,
    smooth,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    EmptySelectionError,
    InvalidPatchGridError,
    Mask,
    PatchGrid,
    RectangleSelection,
    SelectionCrsTransformError,
    SelectionError,
    SelectionOutsidePatchError,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import (
    MAX_PLAN_STEPS,
    AddSelection,
    Clear,
    EditPlan,
    EditPlanTooLargeError,
    InvalidMaskStepError,
    InvalidSmoothRadiusError,
    Invert,
    MaskGridMismatchError,
    MaskStep,
    RemoveSelection,
    Smooth,
)

pytestmark = pytest.mark.geo

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = json.loads((ROOT / "tests/fixtures/geo/geo-0703/manifest.json").read_text("utf-8"))


class Identity:
    def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
        return lon, lat


def make_grid() -> PatchGrid:
    grid = MANIFEST["grid"]
    return PatchGrid(grid["crs"], tuple(grid["transform"]), grid["width"], grid["height"])


def make_mask(*rows: str) -> Mask:
    return Mask(len(rows[0]), len(rows), bytes(int(value) for row in rows for value in row))


def test_boolean_operations_are_binary_and_immutable() -> None:
    original = make_mask("101", "011")
    other = make_mask("010", "001")
    assert add(original, other) == make_mask("111", "011")
    assert remove(original, other) == make_mask("101", "010")
    assert invert(original) == make_mask("010", "100")
    assert clear(original) == make_mask("000", "000")
    assert clear(original).bbox is None
    assert original == make_mask("101", "011")
    assert other == make_mask("010", "001")


@pytest.mark.parametrize("operation", [add, remove])
def test_different_grid_rejected_even_with_same_pixel_count(
    operation: Callable[[Mask, Mask], Mask],
) -> None:
    with pytest.raises(MaskGridMismatchError):
        operation(make_mask("00", "00", "00"), make_mask("000", "000"))


@pytest.mark.parametrize("width,height", [(0, 2), (2, 0)])
def test_zero_dimensions_rejected(width: int, height: int) -> None:
    with pytest.raises(SelectionError):
        Mask(width, height, b"")
    with pytest.raises(InvalidPatchGridError):
        PatchGrid("EPSG:4326", (1, 0, 0, 0, -1, 0), width, height)


@pytest.mark.parametrize("radius", [0, 33, True, 1.0, "1"])
def test_invalid_radius(radius: Any) -> None:
    with pytest.raises(InvalidSmoothRadiusError):
        smooth(make_mask("1"), radius)
    with pytest.raises(InvalidSmoothRadiusError):
        Smooth(radius)


@pytest.mark.parametrize("vector", MANIFEST["morphology"])
def test_smoothing_vectors(vector: dict[str, Any]) -> None:
    original = make_mask(*vector["input"])
    expected = make_mask(*vector["expected"])
    result = smooth(original, vector["radius"])
    assert result == expected and result is not original
    assert smooth(original, vector["radius"]) == result
    assert original == make_mask(*vector["input"])


@pytest.mark.parametrize("radius", [1, 2, 5, 32])
def test_smoothing_matches_disk_and_patch_border_oracle(radius: int) -> None:
    original = make_mask(
        "100010001",
        "001111100",
        "011010110",
        "011111110",
        "011111110",
        "001111100",
        "000000001",
    )
    disk = [
        (dx, dy)
        for dy in range(-radius, radius + 1)
        for dx in range(-radius, radius + 1)
        if dx * dx + dy * dy <= radius * radius
    ]
    coordinates = [(x, y) for y in range(original.height) for x in range(original.width)]
    values = {(x, y): original.is_set(x, y) for x, y in coordinates}
    for eroding in (False, True, True, False):
        reduce = all if eroding else any
        values = {
            (x, y): reduce(values.get((x + dx, y + dy), eroding) for dx, dy in disk)
            for x, y in coordinates
        }
    assert smooth(original, radius).data == bytes(values[cell] for cell in coordinates)


def test_plan_is_ordered_serializable_and_starts_empty() -> None:
    grid = make_grid()
    transform = Identity()
    pick = RectangleSelection((1, -1), (3, -3))
    cut = RectangleSelection((2, -1), (3, -3))
    steps: list[MaskStep] = [Invert(), Clear(), AddSelection(pick), RemoveSelection(cut), Invert()]
    plan = EditPlan(steps)
    steps.clear()
    assert apply_plan(grid, plan, transform) == make_mask("11111", "10111", "10111", "11111")
    assert apply_plan(grid, EditPlan([]), transform).count == 0
    serialized = json.loads(json.dumps(plan.to_list()))
    assert [step["operation"] for step in serialized] == [
        "invert",
        "clear",
        "add_selection",
        "remove_selection",
        "invert",
    ]
    assert serialized[2]["selection"] == {"corner_a": [1, -1], "corner_b": [3, -3]}
    assert EditPlan([Smooth(1)]).to_list() == [{"operation": "smooth", "radius": 1}]


def test_plan_applies_smoothing() -> None:
    grid = make_grid()
    pick = RectangleSelection((0, 0), (1, -1))
    assert apply_plan(grid, EditPlan([AddSelection(pick), Smooth(1)]), Identity()).count == 0


def test_plan_step_limit_and_invalid_step() -> None:
    plan = EditPlan((Invert(),) * MAX_PLAN_STEPS)
    assert apply_plan(make_grid(), plan, Identity()).count == 0
    with pytest.raises(EditPlanTooLargeError):
        EditPlan((*plan.steps, Invert()))
    with pytest.raises(InvalidMaskStepError):
        EditPlan([*plan.steps[:-1], cast(MaskStep, "invert")])
    with pytest.raises(InvalidMaskStepError):
        EditPlan([AddSelection(cast(RectangleSelection, object()))])


def test_plan_keeps_memory_bounded_across_steps() -> None:
    side = 256
    grid = PatchGrid("EPSG:4326", (1, 0, 0, 0, -1, 0), side, side)
    plan = EditPlan((Invert(),) * MAX_PLAN_STEPS)
    tracemalloc.start()
    try:
        result = apply_plan(grid, plan, Identity())
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert result.count == 0
    assert peak < 8 * side * side


def test_invalid_inputs_are_rejected_before_building_mask(monkeypatch: pytest.MonkeyPatch) -> None:
    import contexts.editing.application.geo_0703_editor_de_mascara as editor

    def unexpected_allocation(*args: object) -> Mask:
        pytest.fail("Mask allocated before validation")

    monkeypatch.setattr(editor, "Mask", unexpected_allocation)
    with pytest.raises(InvalidPatchGridError):
        apply_plan(cast(PatchGrid, object()), EditPlan([]), Identity())
    with pytest.raises(InvalidMaskStepError):
        apply_plan(make_grid(), cast(EditPlan, []), Identity())
    with pytest.raises(SelectionCrsTransformError):
        apply_plan(make_grid(), EditPlan([]), cast(Identity, object()))


@pytest.mark.parametrize("step", [AddSelection, RemoveSelection])
@pytest.mark.parametrize(
    "selection,error",
    [
        (RectangleSelection((1.125, -1.125), (1.25, -1.25)), EmptySelectionError),
        (RectangleSelection((10, -1), (12, -2)), SelectionOutsidePatchError),
    ],
)
def test_plan_propagates_selection_errors(
    step: type[AddSelection] | type[RemoveSelection],
    selection: RectangleSelection,
    error: type[SelectionError],
) -> None:
    with pytest.raises(error):
        apply_plan(make_grid(), EditPlan([step(selection)]), Identity())


def test_plan_propagates_crs_transform_error() -> None:
    class InvalidTransform:
        def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
            return float("inf"), lat

    pick = RectangleSelection((1, -1), (3, -3))
    with pytest.raises(SelectionCrsTransformError):
        apply_plan(make_grid(), EditPlan([AddSelection(pick)]), InvalidTransform())


def test_maximum_patch_and_radius_benchmark() -> None:
    bench = MANIFEST["benchmark"]
    width, height, radius = bench["width"], bench["height"], bench["radius"]
    row = b"\x01" * (width // 2) + b"\x00" * (width // 2)
    original = Mask(width, height, row * height)

    start = perf_counter()
    result = smooth(original, radius)
    elapsed = perf_counter() - start

    print(f"smooth {width}x{height} at radius {radius}: {elapsed:.3f}s")
    assert result == original
    assert elapsed < bench["max_seconds"]


def test_application_and_domain_import_no_engine_nor_raster() -> None:
    forbidden = {
        "pyproj",
        "rasterio",
        "numpy",
        "scipy",
        "shapely",
        "osgeo",
        "gdal",
        "contexts.raster",
        "contexts.storage",
        "contexts.editing.adapters",
    }
    base = ROOT / "contexts/editing"
    for path in (
        base / "domain/geo_0703_operacoes_de_mascara.py",
        base / "application/geo_0703_editor_de_mascara.py",
    ):
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            modules = []
            if isinstance(node, ast.Import):
                modules = [name.name for name in node.names]
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                modules = [module, *(f"{module}.{name.name}" for name in node.names)]
            for module in modules:
                assert not any(
                    module == name or module.startswith(name + ".") for name in forbidden
                )
