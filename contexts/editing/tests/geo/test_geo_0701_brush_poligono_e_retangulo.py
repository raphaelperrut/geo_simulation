"""GEO-0701: selection rasterization onto a patch grid (numeric vectors)."""

import ast
import json
from pathlib import Path
from typing import Any

import pytest

from contexts.editing.application.geo_0701_brush_poligono_e_retangulo import (
    rasterize_selection,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    BrushStroke,
    EmptySelectionError,
    InvalidPatchGridError,
    InvalidSelectionCoordinateError,
    InvalidSelectionGeometryError,
    Mask,
    MaskTooLargeError,
    PatchGrid,
    PolygonSelection,
    RectangleSelection,
    SelectionCrsTransformError,
    SelectionError,
    SelectionOutsidePatchError,
)

pytestmark = pytest.mark.geo

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = json.loads((ROOT / "tests/fixtures/geo/geo-0701/manifest.json").read_text("utf-8"))
STEP = MANIFEST["step"]
X0, Y0 = MANIFEST["origin"]
G = MANIFEST["grid"]


class Identity:
    def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
        return (lon, lat)


def grid(width: int = G["width"], height: int = G["height"]) -> PatchGrid:
    return PatchGrid(G["crs"], tuple(G["transform"]), width, height)


def at(col: float, row: float) -> tuple[float, float]:
    """Map coordinate of the raster position (col, row) of the fixture grid (exact dyadics)."""
    return (X0 + col * STEP, Y0 - row * STEP)


def cells(mask: Mask) -> set[tuple[int, int]]:
    return {(c, r) for r in range(mask.height) for c in range(mask.width) if mask.is_set(c, r)}


def rect(c0: float, r0: float, c1: float, r1: float) -> RectangleSelection:
    return RectangleSelection(at(c0, r0), at(c1, r1))


def test_rectangle_by_centre_and_bbox() -> None:
    (c0, r0), (c1, r1) = MANIFEST["rectangle"]["cell_corners"]
    mask = rasterize_selection(rect(c0, r0, c1, r1), grid(), Identity())
    assert mask.count == MANIFEST["rectangle"]["expected_count"]
    assert list(mask.bbox or ()) == MANIFEST["rectangle"]["expected_bbox"]
    assert cells(mask) == {(c, r) for c in range(1, 5) for r in range(1, 4)}


def test_rectangle_corner_order_is_irrelevant() -> None:
    a = rasterize_selection(rect(1, 1, 5, 4), grid(), Identity())
    b = rasterize_selection(rect(5, 4, 1, 1), grid(), Identity())
    assert a == b


def test_centre_rule_half_pixel() -> None:
    # Edge at 1.5 passes exactly through the centre of pixel 1: closed left, open right.
    mask = rasterize_selection(rect(1.5, 0, 3.5, 1), grid(), Identity())
    assert cells(mask) == {(1, 0), (2, 0)}
    mask = rasterize_selection(rect(1.25, 0, 3.25, 1), grid(), Identity())
    assert cells(mask) == {(1, 0), (2, 0)}


def test_top_closed_bottom_open_and_adjacent_rectangles_do_not_overlap() -> None:
    top = rasterize_selection(rect(0, 0.5, 4, 2.5), grid(), Identity())
    assert {r for _, r in cells(top)} == {0, 1}
    upper = rasterize_selection(rect(0, 0, 4, 2.5), grid(), Identity())
    lower = rasterize_selection(rect(0, 2.5, 4, 5), grid(), Identity())
    assert cells(upper).isdisjoint(cells(lower))
    assert cells(upper) | cells(lower) == {(c, r) for c in range(4) for r in range(5)}


def test_vertex_on_shared_border_counts_once() -> None:
    left = PolygonSelection((at(0, 0), at(3.5, 3.5), at(0, 6)))
    right = PolygonSelection((at(3.5, 3.5), at(7, 0), at(7, 6)))
    a = cells(rasterize_selection(left, grid(), Identity()))
    b = cells(rasterize_selection(right, grid(), Identity()))
    assert a.isdisjoint(b)


def test_concave_polygon_even_odd() -> None:
    # "U" shape: the notch at columns 3..4 must stay empty.
    u = PolygonSelection(
        (at(0, 0), at(2, 0), at(2, 4), at(5, 4), at(5, 0), at(7, 0), at(7, 6), at(0, 6))
    )
    mask = rasterize_selection(u, grid(), Identity())
    assert (3, 1) not in cells(mask) and (3, 5) in cells(mask)
    assert (0, 0) in cells(mask) and (6, 0) in cells(mask)
    # Rows 0..3: columns 0-1 and 5-6 (4 per row); rows 4..5: 7 columns.
    assert mask.count == 4 * 4 + 2 * 7


def test_brush_point_and_line() -> None:
    dot = rasterize_selection(BrushStroke((at(3.5, 3.5),), 1), grid(), Identity())
    assert cells(dot) == {(3, 3), (2, 3), (4, 3), (3, 2), (3, 4)}
    line = rasterize_selection(BrushStroke((at(1.5, 2.5), at(5.5, 2.5)), 1), grid(), Identity())
    assert cells(line) == {(c, 2) for c in range(0, 7)} | {
        (c, r) for c in range(1, 6) for r in (1, 3)
    }


def test_brush_diagonal_is_union_of_capsules_and_clipped() -> None:
    mask = rasterize_selection(BrushStroke((at(-1.0, -1.0), at(2.5, 2.5)), 2), grid(), Identity())
    assert (0, 0) in cells(mask) and (2, 2) in cells(mask)
    assert all(0 <= c < 8 and 0 <= r < 6 for c, r in cells(mask))
    one = rasterize_selection(BrushStroke((at(1.5, 1.5),), 2), grid(), Identity())
    two = rasterize_selection(BrushStroke((at(1.5, 1.5), at(1.5, 1.5)), 2), grid(), Identity())
    assert one == two


def test_partial_selection_is_clipped_and_outside_is_an_error() -> None:
    mask = rasterize_selection(rect(-3, -3, 2, 2), grid(), Identity())
    assert cells(mask) == {(c, r) for c in range(2) for r in range(2)}
    mask = rasterize_selection(rect(6, 4, 20, 20), grid(), Identity())
    assert cells(mask) == {(6, 4), (7, 4), (6, 5), (7, 5)}
    for outside in (rect(10, 0, 12, 2), rect(-5, -5, 0, 0), rect(0, 6, 3, 9)):
        with pytest.raises(SelectionOutsidePatchError):
            rasterize_selection(outside, grid(), Identity())
    with pytest.raises(SelectionOutsidePatchError):
        rasterize_selection(BrushStroke((at(30, 30),), 3), grid(), Identity())


def test_subpixel_selection_is_empty_error() -> None:
    with pytest.raises(EmptySelectionError):
        rasterize_selection(rect(1.1, 1.1, 1.2, 1.2), grid(), Identity())


def test_polygon_limits() -> None:
    with pytest.raises(InvalidSelectionGeometryError):
        PolygonSelection(((-46.0, -23.0), (-45.0, -23.0)))
    n = MANIFEST["limits"]["polygon_vertices"]
    # Open convex arc (parabola): vertices are distinct and never cross.
    arc = tuple((-46.0 + 0.00002 * i, -23.0 + 1e-9 * i * i) for i in range(n))
    assert len(PolygonSelection(arc).vertices) == n
    with pytest.raises(InvalidSelectionGeometryError):
        PolygonSelection((*arc, (-45.0, -22.0)))
    with pytest.raises(InvalidSelectionGeometryError):
        PolygonSelection((at(0, 0), at(1, 0), at(0, 0)))


def test_polygon_4096_vertices_rasterizes() -> None:
    import math

    n = MANIFEST["limits"]["polygon_vertices"]
    cx, cy = at(4, 3)
    ring = tuple(
        (
            cx + 2.5 * STEP * math.cos(2 * math.pi * i / n),
            cy + 2.5 * STEP * math.sin(2 * math.pi * i / n),
        )
        for i in range(n)
    )
    mask = rasterize_selection(PolygonSelection(ring), grid(), Identity())
    assert 15 <= mask.count <= 25


def test_self_intersecting_and_degenerate_polygons() -> None:
    bow = PolygonSelection((at(0, 0), at(4, 4), at(4, 0), at(0, 4)))
    with pytest.raises(InvalidSelectionGeometryError):
        rasterize_selection(bow, grid(), Identity())
    flat = PolygonSelection((at(0, 1), at(2, 1), at(4, 1)))
    with pytest.raises(InvalidSelectionGeometryError):
        rasterize_selection(flat, grid(), Identity())
    fold = PolygonSelection((at(0, 0), at(4, 0), at(2, 0), at(2, 3)))
    with pytest.raises(InvalidSelectionGeometryError):
        rasterize_selection(fold, grid(), Identity())
    touch = PolygonSelection((at(0, 0), at(4, 0), at(2, 3), at(2, 0), at(2, -2)))
    with pytest.raises(InvalidSelectionGeometryError):
        rasterize_selection(touch, grid(), Identity())


def test_brush_limits() -> None:
    limits = MANIFEST["limits"]
    pts = tuple(at(i % 8, i % 6) for i in range(limits["brush_points"]))
    assert len(BrushStroke(pts, 1).points) == limits["brush_points"]
    with pytest.raises(InvalidSelectionGeometryError):
        BrushStroke((*pts, at(0, 0)), 1)
    with pytest.raises(InvalidSelectionGeometryError):
        BrushStroke((), 1)
    lo, hi = limits["radius"]
    BrushStroke((at(1, 1),), lo)
    BrushStroke((at(1, 1),), hi)
    for bad in (lo - 1, hi + 1, 1.5, True, "3"):
        with pytest.raises(InvalidSelectionGeometryError):
            BrushStroke((at(1, 1),), bad)  # type: ignore[arg-type]


def test_max_radius_brush_covers_whole_patch() -> None:
    mask = rasterize_selection(BrushStroke((at(4, 3),), 256), grid(), Identity())
    assert mask.count == 8 * 6


def test_mask_size_limit_checked_before_allocation() -> None:
    side = MANIFEST["limits"]["mask_side"]
    PatchGrid("EPSG:4326", tuple(G["transform"]), side, side)
    with pytest.raises(MaskTooLargeError):
        PatchGrid("EPSG:4326", tuple(G["transform"]), side + 1, 1)
    with pytest.raises(MaskTooLargeError):
        Mask(1, side + 1, b"")


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_coordinates(bad: float) -> None:
    with pytest.raises(InvalidSelectionCoordinateError):
        BrushStroke(((bad, -23.0),), 1)
    with pytest.raises(InvalidSelectionCoordinateError):
        RectangleSelection((-46.0, bad), (-45.0, -22.0))
    with pytest.raises(InvalidSelectionCoordinateError):
        PolygonSelection(((-46.0, -23.0), (bad, -22.0), (-45.0, -22.0)))


def test_pole_and_antimeridian_are_errors() -> None:
    for lon, lat in (
        (181.0, 0.0),
        (-180.5, 0.0),
        (0.0, 90.5),
        (0.0, -91.0),
        (0.0, 90.0),
        (0.0, -90.0),
    ):
        with pytest.raises(InvalidSelectionCoordinateError):
            BrushStroke(((lon, lat),), 1)
    with pytest.raises(InvalidSelectionCoordinateError):
        PolygonSelection(((179.0, 0.0), (-179.0, 0.0), (-179.0, 1.0)))
    with pytest.raises(InvalidSelectionCoordinateError):
        RectangleSelection((170.0, 0.0), (-170.0, 1.0))


def test_rotated_and_singular_grids_are_refused() -> None:
    bad_grids: list[Any] = [
        (1, 0.1, 0, 0, -1, 0),
        (1, 0, 0, 0.1, -1, 0),
        (0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 1, 0),
        (-1, 0, 0, 0, -1, 0),
        (1, 0, float("nan"), 0, -1, 0),
        (float("inf"), 0, 0, 0, -1, 0),
        (1, 0, 0, 0, -1),
    ]
    for t in bad_grids:
        with pytest.raises(InvalidPatchGridError):
            PatchGrid("EPSG:4326", t, 4, 4)
    for crs in ("4326", "WGS84", "EPSG:", "EPSG:4326\n"):
        with pytest.raises(InvalidPatchGridError):
            PatchGrid(crs, (1, 0, 0, 0, -1, 0), 4, 4)
    with pytest.raises(InvalidPatchGridError):
        PatchGrid("EPSG:4326", (1, 0, 0, 0, -1, 0), 0, 4)


def test_failing_or_non_finite_port_is_a_selection_error() -> None:
    class Boom:
        def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
            raise RuntimeError("secret engine detail")

    class Inf:
        def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
            return (float("inf"), 0.0)

    for port in (Boom(), Inf()):
        with pytest.raises(SelectionCrsTransformError) as caught:
            rasterize_selection(rect(1, 1, 3, 3), grid(), port)
        assert "secret" not in str(caught.value)
        assert caught.value.__cause__ is None and caught.value.__context__ is None


def test_determinism() -> None:
    selection = BrushStroke((at(0.3, 0.7), at(6.1, 4.9), at(2.2, 5.5)), 2)
    first = rasterize_selection(selection, grid(), Identity())
    assert all(rasterize_selection(selection, grid(), Identity()) == first for _ in range(3))
    assert first.count == len(cells(first))


# ------------------------------------------------------------------ adapter / CRS


@pytest.mark.parametrize("crs", MANIFEST["crs_cases"])
def test_adapter_crs_alignment(crs: str) -> None:
    pytest.importorskip("pyproj")
    from pyproj import Transformer

    from contexts.editing.adapters.geo_0701_brush_poligono_e_retangulo import (
        pyproj_selection_crs_transform,
    )

    port = pyproj_selection_crs_transform(crs)
    # Patch of 40x30 pixels of 10 m (or 1e-4 deg) around São Paulo, north-up.
    to_crs = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    ox, oy = to_crs.transform(-46.6333, -23.5505)
    size = 1e-4 if crs == "EPSG:4326" else 10.0
    patch = PatchGrid(crs, (size, 0, ox, 0, -size, oy), 40, 30)
    # Selection from the patch's own pixel corners (via the inverse) must land in the patch.
    back = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    p0 = back.transform(ox + 5 * size, oy - 5 * size)
    p1 = back.transform(ox + 25 * size, oy - 20 * size)
    mask = rasterize_selection(RectangleSelection(p0, p1), patch, port)
    assert mask.bbox is not None
    min_c, min_r, max_c, max_r = mask.bbox
    assert abs(min_c - 5) <= 1 and abs(max_c - 24) <= 1
    assert abs(min_r - 5) <= 1 and abs(max_r - 19) <= 1
    again = rasterize_selection(RectangleSelection(p0, p1), patch, port)
    assert again == mask


def test_adapter_hides_engine_errors() -> None:
    pytest.importorskip("pyproj")
    from contexts.editing.adapters.geo_0701_brush_poligono_e_retangulo import (
        pyproj_selection_crs_transform,
    )

    for bad in ("EPSG:999999", "EPSG:", "nope", "EPSG:4326\n"):
        with pytest.raises(SelectionCrsTransformError) as caught:
            pyproj_selection_crs_transform(bad)
        assert caught.value.__cause__ is None and caught.value.__context__ is None
        assert str(caught.value) == "CRS transformation failed"
    port = pyproj_selection_crs_transform("EPSG:3857")
    with pytest.raises(SelectionCrsTransformError) as caught:
        port.to_patch_crs(0.0, 91.0)
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    with pytest.raises(SelectionCrsTransformError):
        port.to_patch_crs(float("nan"), 0.0)
    # always_xy: (lon, lat) order, 3857 x for lon=1 deg is ~111319 m.
    x, y = port.to_patch_crs(1.0, 0.0)
    assert abs(x - 111319.49) < 1 and abs(y) < 1e-6


def test_error_family() -> None:
    for exc in (InvalidSelectionGeometryError, SelectionOutsidePatchError, MaskTooLargeError):
        assert issubclass(exc, SelectionError) and issubclass(exc, ValueError)


# ------------------------------------------------------------------ AST boundaries


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text("utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def test_application_and_domain_import_no_engine_nor_raster() -> None:
    engines = ("pyproj", "rasterio", "numpy", "shapely", "contexts.raster", "contexts.storage")
    base = ROOT / "contexts/editing"
    for path in (
        base / "application/geo_0701_brush_poligono_e_retangulo.py",
        base / "domain/geo_0701_selecao_e_mascara.py",
    ):
        for name in _imports(path):
            assert not name.startswith(engines), (path.name, name)
    assert any(
        n.startswith("pyproj")
        for n in _imports(base / "adapters/geo_0701_brush_poligono_e_retangulo.py")
    )
