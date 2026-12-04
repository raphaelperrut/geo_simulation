"""Export validated Editing masks through local writer ports."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAX_MASK_SIDE,
    Affine,
    Mask,
    PatchGrid,
)
from contexts.editing.domain.geo_0704_export_errors import (
    ExportTooLargeError,
    ExportWriteError,
    InvalidExportRequestError,
)

MAX_PREVIEW_SIDE = 256


@dataclass(frozen=True, slots=True)
class ExportedMask:
    """Artifact metadata. The path is valid only inside the export session."""

    path: Path
    format: Literal["png", "geotiff"]
    width: int
    height: int
    size_bytes: int
    sha256: str
    crs: str | None = None
    transform: Affine | None = None


class MaskPngWriter(Protocol):
    def write_png(self, mask: Mask) -> ExportedMask: ...


class MaskGeoTiffWriter(Protocol):
    def write_geotiff(self, mask: Mask, grid: PatchGrid) -> ExportedMask: ...


def _validate_mask(mask: Mask) -> None:
    if type(mask) is not Mask:
        raise InvalidExportRequestError("a validated Editing mask is required")
    if max(mask.width, mask.height) > MAX_MASK_SIDE:
        raise ExportTooLargeError("mask exceeds the maximum export dimensions")


def export_mask_png(mask: Mask, writer: MaskPngWriter) -> ExportedMask:
    """Export the full-resolution mask as grayscale PNG."""
    _validate_mask(mask)
    if not callable(getattr(writer, "write_png", None)):
        raise InvalidExportRequestError("a PNG writer is required")
    try:
        return writer.write_png(mask)
    except Exception:
        raise ExportWriteError("mask PNG export failed") from None


def export_mask_geotiff(mask: Mask, grid: PatchGrid, writer: MaskGeoTiffWriter) -> ExportedMask:
    """Export the binary mask on its original patch grid."""
    _validate_mask(mask)
    if type(grid) is not PatchGrid or (grid.width, grid.height) != (mask.width, mask.height):
        raise InvalidExportRequestError("mask dimensions must match a validated patch grid")
    if not callable(getattr(writer, "write_geotiff", None)):
        raise InvalidExportRequestError("a GeoTIFF writer is required")
    try:
        return writer.write_geotiff(mask, grid)
    except Exception:
        raise ExportWriteError("mask GeoTIFF export failed") from None


def export_mask_preview(mask: Mask, writer: MaskPngWriter) -> ExportedMask:
    """Make a PNG with a maximum side of 256, retaining any selected pixel per block."""
    _validate_mask(mask)
    longest = max(mask.width, mask.height)
    if longest <= MAX_PREVIEW_SIDE:
        return export_mask_png(mask, writer)

    width = (mask.width * MAX_PREVIEW_SIDE + longest - 1) // longest
    height = (mask.height * MAX_PREVIEW_SIDE + longest - 1) // longest
    columns = [i * mask.width // width for i in range(width + 1)]
    preview = bytearray(width * height)
    for row in range(height):
        top = row * mask.height // height
        bottom = (row + 1) * mask.height // height
        for col, (left, right) in enumerate(zip(columns, columns[1:], strict=False)):
            preview[row * width + col] = any(
                mask.data.find(1, y * mask.width + left, y * mask.width + right) != -1
                for y in range(top, bottom)
            )
    return export_mask_png(Mask(width, height, bytes(preview)), writer)
