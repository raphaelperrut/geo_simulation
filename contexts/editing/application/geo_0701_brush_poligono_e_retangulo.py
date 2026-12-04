"""GEO-0701 rasterization of rectangle, polygon and brush selections onto a patch grid.

Inputs are EPSG:4326 map coordinates, converted to the patch CRS through the
SelectionCrsTransform port. Rule: pixel centre (+0.5), even-odd, closed on the
left/top and open on the right/bottom, so adjacent selections never share a
pixel. Parts outside the patch are clipped; a selection fully outside is an
error. Pure Python: the engine lives in the adapter.
"""

import math
from collections.abc import Sequence
from typing import Protocol

from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    BrushStroke,
    EmptySelectionError,
    InvalidSelectionGeometryError,
    MapPoint,
    Mask,
    PatchGrid,
    PolygonSelection,
    RectangleSelection,
    SelectionCrsTransformError,
    SelectionError,
    SelectionOutsidePatchError,
)

Selection = RectangleSelection | PolygonSelection | BrushStroke
Pixel = tuple[float, float]


class SelectionCrsTransform(Protocol):
    """Converts one EPSG:4326 (lon, lat) point to the patch CRS (x, y)."""

    def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]: ...


def rasterize_selection(
    selection: Selection, grid: PatchGrid, transform: SelectionCrsTransform
) -> Mask:
    """Rasterize a selection into a Mask aligned to ``grid``."""
    # Selection and grid were validated at construction: nothing is allocated yet.
    if isinstance(selection, BrushStroke):
        pixels = _to_pixels(selection.points, grid, transform)
        radius = float(selection.radius_px)
        touches = _brush_touches(pixels, radius, grid)
        rows = _brush_rows(pixels, radius, grid) if touches else {}
    elif isinstance(selection, (RectangleSelection, PolygonSelection)):
        ring = selection.ring if isinstance(selection, RectangleSelection) else selection.vertices
        pixels = _to_pixels(ring, grid, transform)
        _check_simple_ring(pixels)
        touches = _polygon_touches(pixels, grid)
        rows = _polygon_rows(pixels, grid) if touches else {}
    else:
        raise InvalidSelectionGeometryError("unsupported selection type")
    if not touches:
        raise SelectionOutsidePatchError("selection is outside the patch")
    mask = _build_mask(grid, rows)
    if mask.count == 0:
        raise EmptySelectionError("selection covers no pixel centre of the patch")
    return mask


def _to_pixels(
    points: Sequence[MapPoint], grid: PatchGrid, transform: SelectionCrsTransform
) -> list[Pixel]:
    pixels: list[Pixel] = []
    for lon, lat in points:
        x = y = math.nan
        failed = False
        try:
            x, y = transform.to_patch_crs(lon, lat)
            x, y = float(x), float(y)
        except Exception:
            failed = True
        # Raised outside the handler: the engine exception is not retained.
        if failed or not (math.isfinite(x) and math.isfinite(y)):
            raise SelectionCrsTransformError("CRS transformation failed")
        col, row = grid.to_raster(x, y)
        if not (math.isfinite(col) and math.isfinite(row)):
            raise SelectionCrsTransformError("CRS transformation failed")
        pixels.append((col, row))
    return pixels


def _build_mask(grid: PatchGrid, rows: dict[int, list[tuple[int, int]]]) -> Mask:
    width = grid.width
    data = bytearray(width * grid.height)
    for row, spans in rows.items():
        base = row * width
        for first, last in spans:
            first, last = max(first, 0), min(last, width - 1)
            if first <= last:
                data[base + first : base + last + 1] = b"\x01" * (last - first + 1)
    return Mask(width, grid.height, bytes(data))


# ---------------------------------------------------------------- polygon


def _polygon_touches(pixels: Sequence[Pixel], grid: PatchGrid) -> bool:
    xs = [p[0] for p in pixels]
    ys = [p[1] for p in pixels]
    return max(xs) > 0 and min(xs) < grid.width and max(ys) > 0 and min(ys) < grid.height


def _polygon_rows(pixels: Sequence[Pixel], grid: PatchGrid) -> dict[int, list[tuple[int, int]]]:
    crossings: dict[int, list[float]] = {}
    count = len(pixels)
    for index in range(count):
        (x0, y0), (x1, y1) = pixels[index], pixels[(index + 1) % count]
        if y0 == y1:
            continue
        if y0 > y1:
            x0, y0, x1, y1 = x1, y1, x0, y0
        # Half-open in y (top included, bottom excluded) for rows whose centre is covered.
        first = max(math.ceil(max(y0, -1.0) - 0.5), 0)
        last = min(math.ceil(min(y1, grid.height + 1.0) - 0.5) - 1, grid.height - 1)
        slope = (x1 - x0) / (y1 - y0)
        for row in range(first, last + 1):
            crossings.setdefault(row, []).append(x0 + (row + 0.5 - y0) * slope)
    rows: dict[int, list[tuple[int, int]]] = {}
    for row, xs in crossings.items():
        xs.sort()
        spans = []
        for left, right in zip(xs[0::2], xs[1::2], strict=False):
            # Centre c+0.5 is inside when left <= c+0.5 < right.
            spans.append(
                (
                    _clip_col(math.ceil(left - 0.5), grid),
                    _clip_col(math.ceil(right - 0.5) - 1, grid),
                )
            )
        rows[row] = spans
    return rows


def _clip_col(value: int, grid: PatchGrid) -> int:
    return max(-1, min(value, grid.width))


def _cross(o: Pixel, a: Pixel, b: Pixel) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _on_segment(p: Pixel, a: Pixel, b: Pixel) -> bool:
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def _segments_touch(a: Pixel, b: Pixel, c: Pixel, d: Pixel) -> bool:
    d1, d2 = _cross(a, b, c), _cross(a, b, d)
    d3, d4 = _cross(c, d, a), _cross(c, d, b)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True
    return (
        (d1 == 0 and _on_segment(c, a, b))
        or (d2 == 0 and _on_segment(d, a, b))
        or (d3 == 0 and _on_segment(a, c, d))
        or (d4 == 0 and _on_segment(b, c, d))
    )


def _check_simple_ring(pixels: Sequence[Pixel]) -> None:
    """Reject repeated points, zero area and any self-intersection (sweep on x)."""
    count = len(pixels)
    if len(set(pixels)) != count:
        raise InvalidSelectionGeometryError("polygon collapses vertices in the patch grid")
    area2 = sum(
        pixels[i][0] * pixels[(i + 1) % count][1] - pixels[(i + 1) % count][0] * pixels[i][1]
        for i in range(count)
    )
    if area2 == 0:
        raise InvalidSelectionGeometryError("polygon has zero area")
    segments = sorted(range(count), key=lambda i: min(pixels[i][0], pixels[(i + 1) % count][0]))
    reach = [max(pixels[i][0], pixels[(i + 1) % count][0]) for i in range(count)]
    for position, i in enumerate(segments):
        a, b = pixels[i], pixels[(i + 1) % count]
        for j in segments[position + 1 :]:
            c, d = pixels[j], pixels[(j + 1) % count]
            if min(c[0], d[0]) > reach[i]:
                break
            if max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]):
                continue
            if (i + 1) % count == j or (j + 1) % count == i:
                shared, far_i, far_j = (b, a, d) if (i + 1) % count == j else (a, b, c)
                # Adjacent edges may only meet at the shared vertex (no fold-back).
                if _cross(shared, far_i, far_j) == 0 and (
                    (far_i[0] - shared[0]) * (far_j[0] - shared[0])
                    + (far_i[1] - shared[1]) * (far_j[1] - shared[1])
                    > 0
                ):
                    raise InvalidSelectionGeometryError("polygon is self-intersecting")
            elif _segments_touch(a, b, c, d):
                raise InvalidSelectionGeometryError("polygon is self-intersecting")


# ------------------------------------------------------------------ brush


def _brush_touches(pixels: Sequence[Pixel], radius: float, grid: PatchGrid) -> bool:
    xs = [p[0] for p in pixels]
    ys = [p[1] for p in pixels]
    return (
        max(xs) + radius > 0
        and min(xs) - radius < grid.width
        and max(ys) + radius > 0
        and min(ys) - radius < grid.height
    )


def _solve(coef: float, const: float, low: float, high: float) -> tuple[float, float]:
    """x-interval where low <= coef*x + const <= high."""
    if coef == 0:
        return (-math.inf, math.inf) if low <= const <= high else (math.inf, -math.inf)
    x0, x1 = (low - const) / coef, (high - const) / coef
    return (min(x0, x1), max(x0, x1))


def _capsule_span(a: Pixel, b: Pixel, radius: float, yc: float) -> tuple[float, float] | None:
    """x-interval of the capsule (segment ab, radius) on the horizontal line y=yc."""
    lefts: list[float] = []
    rights: list[float] = []
    for px, py in (a, b):
        dy = yc - py
        rest = radius * radius - dy * dy
        if rest >= 0:
            half = math.sqrt(rest)
            lefts.append(px - half)
            rights.append(px + half)
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    if length > 0:
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        nx, ny = -uy, ux
        s_lo, s_hi = _solve(ux, (yc - a[1]) * uy - a[0] * ux, 0.0, length)
        t_lo, t_hi = _solve(nx, (yc - a[1]) * ny - a[0] * nx, -radius, radius)
        low, high = max(s_lo, t_lo), min(s_hi, t_hi)
        if low <= high:
            lefts.append(low)
            rights.append(high)
    if not lefts:
        return None
    return (min(lefts), max(rights))


def _brush_rows(
    pixels: Sequence[Pixel], radius: float, grid: PatchGrid
) -> dict[int, list[tuple[int, int]]]:
    rows: dict[int, list[tuple[int, int]]] = {}
    segments = (
        [(pixels[0], pixels[0])]
        if len(pixels) == 1
        else list(zip(pixels, pixels[1:], strict=False))
    )
    for a, b in segments:
        top = max(math.ceil(min(a[1], b[1]) - radius - 0.5), 0)
        bottom = min(math.floor(max(a[1], b[1]) + radius - 0.5), grid.height - 1)
        for row in range(top, bottom + 1):
            span = _capsule_span(a, b, radius, row + 0.5)
            if span is None:
                continue
            # Closed boundary: centre at distance <= radius is covered.
            first = _clip_col(math.ceil(span[0] - 0.5), grid)
            last = _clip_col(math.floor(span[1] - 0.5), grid)
            if first <= last:
                rows.setdefault(row, []).append((first, last))
    return rows


__all__ = [
    "BrushStroke",
    "PolygonSelection",
    "RectangleSelection",
    "Selection",
    "SelectionCrsTransform",
    "SelectionError",
    "rasterize_selection",
]
