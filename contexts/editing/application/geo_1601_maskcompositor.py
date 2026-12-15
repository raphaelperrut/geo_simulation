"""GEO-1601 MaskCompositor (Editing): pure, deterministic composition of AI output.

Inside the mask the AI output is used; outside it the original is preserved byte
for byte. The optional alpha band of the AI output scales the blend weight and
the feather ramps inward from the mask border, so pixels outside the mask are
never touched. CRS, transform and metadata come from the original. No AI, no I/O.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from contexts.editing.domain.errors import EditingError
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask, PatchGrid

MAX_FEATHER_RADIUS_PX = 256
SUPPORTED_DTYPES = (np.dtype("uint8"), np.dtype("uint16"), np.dtype("float32"))

Pixels = npt.NDArray[Any]


class CompositionError(EditingError):
    """The composition inputs are invalid."""


class CompositionSizeMismatchError(CompositionError):
    """Original, AI output and mask do not share width and height."""


class EmptyCompositionMaskError(CompositionError):
    """The mask selects no pixel."""


class UnsupportedCompositionDtypeError(CompositionError):
    """The raster dtype is not supported (uint8, uint16 and float32 only)."""


class InvalidFeatherRadiusError(CompositionError):
    """The feather radius is not an integer within 0..256."""


class CompositionGeoreferenceMismatchError(CompositionError):
    """Original and AI output declare different CRS or transform."""


@dataclass(frozen=True, slots=True)
class GeoRaster:
    """Bands-first raster (bands, height, width) with optional georeferencing.

    ``alpha_band`` is the index of the alpha band, or None when fully opaque.
    ``metadata`` is an immutable copy of the georeferenced tags.
    """

    data: Pixels
    grid: PatchGrid | None = None
    alpha_band: int | None = None
    metadata: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.data, np.ndarray) or self.data.ndim != 3:
            raise CompositionError("raster data must be a (bands, height, width) array")
        if self.data.dtype not in SUPPORTED_DTYPES:
            raise UnsupportedCompositionDtypeError(
                f"unsupported dtype {self.data.dtype}; use uint8, uint16 or float32"
            )
        bands, height, width = self.data.shape
        if min(bands, height, width) < 1:
            raise CompositionError("raster must have at least one band and one pixel")
        if self.grid is not None and (self.grid.width, self.grid.height) != (width, height):
            raise CompositionError("raster dimensions must match its grid")
        if self.alpha_band is not None and (
            not isinstance(self.alpha_band, int)
            or isinstance(self.alpha_band, bool)
            or not 0 <= self.alpha_band < bands
        ):
            raise CompositionError("alpha band index is out of range")
        if self.data.dtype.kind == "f" and not bool(np.isfinite(self.data).all()):
            raise CompositionError("float rasters must be finite")
        if isinstance(self.metadata, Mapping):
            object.__setattr__(self, "metadata", tuple(sorted(self.metadata.items())))
        frozen = np.array(self.data, copy=True)
        frozen.setflags(write=False)
        object.__setattr__(self, "data", frozen)

    @property
    def width(self) -> int:
        return int(self.data.shape[2])

    @property
    def height(self) -> int:
        return int(self.data.shape[1])


def _alpha_scale(raster: GeoRaster) -> npt.NDArray[np.float64] | None:
    if raster.alpha_band is None:
        return None
    alpha = raster.data[raster.alpha_band].astype(np.float64)
    if raster.data.dtype.kind == "f":
        clipped: npt.NDArray[np.float64] = np.clip(alpha, 0.0, 1.0)
        return clipped
    scaled: npt.NDArray[np.float64] = alpha / float(np.iinfo(raster.data.dtype).max)
    return scaled


def _feather_weights(selected: npt.NDArray[np.bool_], radius: int) -> npt.NDArray[np.float64]:
    """Weight 1 inside; ramps inward over ``radius`` pixels (8-neighbour distance)."""
    if radius == 0:
        return selected.astype(np.float64)
    distance = np.zeros(selected.shape, dtype=np.int32)
    current = selected
    for _ in range(radius):
        padded = np.pad(current, 1, mode="edge")
        eroded = current.copy()
        height, width = current.shape
        for dy in range(3):
            for dx in range(3):
                eroded &= padded[dy : dy + height, dx : dx + width]
        distance += eroded
        current = eroded
        if not current.any():
            break
    # distance counts how many erosions a pixel survived (0 on the border ring).
    weights = (distance + 1.0) / (radius + 1.0)
    return np.where(selected, np.minimum(weights, 1.0), 0.0)


def compose(
    original: GeoRaster,
    ai_output: GeoRaster,
    mask: Mask,
    feather_radius_px: int = 0,
) -> GeoRaster:
    """Compose ``ai_output`` over ``original`` inside ``mask``.

    ``feather_radius_px`` 0 gives a hard edge. The result keeps the original's
    CRS, transform, alpha band index and metadata; inputs are never mutated.
    """
    if type(original) is not GeoRaster or type(ai_output) is not GeoRaster:
        raise CompositionError("original and AI output must be GeoRaster instances")
    if type(mask) is not Mask:
        raise CompositionError("a validated Editing mask is required")
    if (
        not isinstance(feather_radius_px, int)
        or isinstance(feather_radius_px, bool)
        or not 0 <= feather_radius_px <= MAX_FEATHER_RADIUS_PX
    ):
        raise InvalidFeatherRadiusError(
            f"feather radius must be an integer within 0..{MAX_FEATHER_RADIUS_PX}"
        )
    if (original.width, original.height) != (ai_output.width, ai_output.height) or (
        original.width,
        original.height,
    ) != (mask.width, mask.height):
        raise CompositionSizeMismatchError("original, AI output and mask must share dimensions")
    if original.data.dtype != ai_output.data.dtype:
        raise UnsupportedCompositionDtypeError("original and AI output must share a dtype")
    if original.data.shape[0] != ai_output.data.shape[0]:
        raise CompositionError("original and AI output must have the same band count")
    if original.alpha_band != ai_output.alpha_band:
        raise CompositionError("original and AI output must declare the same alpha band")
    if original.grid is not None and ai_output.grid is not None and original.grid != ai_output.grid:
        raise CompositionGeoreferenceMismatchError("original and AI output grids differ")
    if not mask.data.count(1):
        raise EmptyCompositionMaskError("the mask selects no pixel")

    selected = np.frombuffer(mask.data, dtype=np.uint8).reshape(mask.height, mask.width) == 1
    weight = _feather_weights(selected, feather_radius_px)
    ai_alpha = _alpha_scale(ai_output)

    source = original.data
    target = ai_output.data
    result = np.array(source, copy=True)
    colour_weight = weight if ai_alpha is None else weight * ai_alpha
    integer = source.dtype.kind != "f"
    for band in range(source.shape[0]):
        w = weight if band == original.alpha_band else colour_weight
        blended = source[band].astype(np.float64) * (1.0 - w) + target[band].astype(np.float64) * w
        if integer:
            limit = float(np.iinfo(source.dtype).max)
            blended = np.clip(np.floor(blended + 0.5), 0.0, limit)
        result[band] = np.where(w > 0.0, blended.astype(source.dtype), source[band])
    return GeoRaster(result, original.grid, original.alpha_band, original.metadata)
