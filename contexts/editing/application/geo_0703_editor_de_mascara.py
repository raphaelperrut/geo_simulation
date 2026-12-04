"""Execute GEO-0703 mask operations using GEO-0701 masks and selections."""

from math import isqrt
from typing import assert_never

from contexts.editing.application.geo_0701_brush_poligono_e_retangulo import (
    SelectionCrsTransform,
    rasterize_selection,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    InvalidPatchGridError,
    Mask,
    PatchGrid,
    SelectionCrsTransformError,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import (
    AddSelection,
    Clear,
    EditPlan,
    InvalidMaskStepError,
    Invert,
    MaskGridMismatchError,
    RemoveSelection,
    Smooth,
    validate_smooth_radius,
)

_INVERT_BYTES = bytes.maketrans(b"\x00\x01", b"\x01\x00")
_TO_BINARY_TEXT = bytes.maketrans(b"\x00\x01", b"01")
_FROM_BINARY_TEXT = bytes.maketrans(b"01", b"\x00\x01")


def _validate_mask(mask: Mask) -> None:
    if type(mask) is not Mask:
        raise InvalidMaskStepError("a GEO-0701 Mask is required")


def _validate_pair(mask: Mask, other: Mask) -> None:
    _validate_mask(mask)
    _validate_mask(other)
    if mask.width != other.width or mask.height != other.height:
        raise MaskGridMismatchError("masks must have the same width and height")


def add(mask: Mask, other: Mask) -> Mask:
    """Union of two masks with matching dimensions."""
    _validate_pair(mask, other)
    data = int.from_bytes(mask.data, "little") | int.from_bytes(other.data, "little")
    return Mask(mask.width, mask.height, data.to_bytes(len(mask.data), "little"))


def remove(mask: Mask, other: Mask) -> Mask:
    """Clear the pixels selected by the second mask."""
    _validate_pair(mask, other)
    data = int.from_bytes(mask.data, "little") & ~int.from_bytes(other.data, "little")
    return Mask(mask.width, mask.height, data.to_bytes(len(mask.data), "little"))


def invert(mask: Mask) -> Mask:
    _validate_mask(mask)
    return Mask(mask.width, mask.height, mask.data.translate(_INVERT_BYTES))


def clear(mask: Mask) -> Mask:
    _validate_mask(mask)
    return Mask(mask.width, mask.height, bytes(len(mask.data)))


def _dilate(rows: list[int], spans: tuple[int, ...], width_mask: int) -> list[int]:
    """Dilate packed rows, treating missing rows and columns as zero."""
    height = len(rows)
    result = [0] * height
    max_window_bits = (2 * spans[0] + 1).bit_length()
    for row_index, row in enumerate(rows):
        if not row:
            continue
        # Each entry covers a window twice as wide as the preceding entry.
        windows = [row]
        for power in range(max_window_bits - 1):
            windows.append(windows[-1] | (windows[-1] << (1 << power)))
        for offset, span in enumerate(spans):
            top, bottom = row_index - offset, row_index + offset
            if top < 0 and bottom >= height:
                break
            window_size = 2 * span + 1
            power = window_size.bit_length() - 1
            window = windows[power]
            # Two overlapping power-of-two windows cover the exact disk span.
            shift = window_size - (1 << power)
            expanded = ((window | (window << shift)) >> span) & width_mask
            if top >= 0:
                result[top] |= expanded
            if offset and bottom < height:
                result[bottom] |= expanded
    return result


def _erode(rows: list[int], spans: tuple[int, ...], width_mask: int) -> list[int]:
    # Complementing dilation gives erosion with selected pixels outside the patch.
    dilated = _dilate([width_mask ^ row for row in rows], spans, width_mask)
    return [width_mask ^ row for row in dilated]


def smooth(mask: Mask, radius: int) -> Mask:
    """Close (dilate, erode), then open (erode, dilate) with a discrete disk.

    The disk includes integer offsets dx, dy where dx² + dy² <= radius².
    Outside the patch pixels are zero in dilation and one in erosion. On
    packed rows each pass costs O(height × ceil(width/word) × radius) word
    operations and holds O(height × ceil(width/word)) words. Conversion to
    and from GEO-0701's byte representation is linear in the pixel count.
    """
    _validate_mask(mask)
    validate_smooth_radius(radius)
    width = mask.width
    width_mask = (1 << width) - 1
    spans = tuple(isqrt(radius * radius - dy * dy) for dy in range(radius + 1))
    rows = [
        int(mask.data[start : start + width].translate(_TO_BINARY_TEXT), 2)
        for start in range(0, len(mask.data), width)
    ]
    rows = _dilate(rows, spans, width_mask)
    rows = _erode(rows, spans, width_mask)
    rows = _erode(rows, spans, width_mask)
    rows = _dilate(rows, spans, width_mask)
    data = b"".join(
        format(row, f"0{width}b").encode("ascii").translate(_FROM_BINARY_TEXT) for row in rows
    )
    return Mask(width, mask.height, data)


def apply_plan(grid: PatchGrid, plan: EditPlan, transform: SelectionCrsTransform) -> Mask:
    """Start empty and apply each validated step, keeping only the current mask."""
    if type(grid) is not PatchGrid:
        raise InvalidPatchGridError("a GEO-0701 PatchGrid is required")
    if type(plan) is not EditPlan:
        raise InvalidMaskStepError("a validated EditPlan is required")
    if not callable(getattr(transform, "to_patch_crs", None)):
        raise SelectionCrsTransformError("a selection CRS transform is required")

    mask = Mask(grid.width, grid.height, bytes(grid.width * grid.height))
    for step in plan.steps:
        match step:
            case AddSelection(selection):
                mask = add(mask, rasterize_selection(selection, grid, transform))
            case RemoveSelection(selection):
                mask = remove(mask, rasterize_selection(selection, grid, transform))
            case Smooth(radius):
                mask = smooth(mask, radius)
            case Invert():
                mask = invert(mask)
            case Clear():
                mask = clear(mask)
            case _:
                assert_never(step)
    return mask
