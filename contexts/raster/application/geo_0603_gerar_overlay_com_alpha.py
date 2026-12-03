"""Build an RGBA overlay from a uint8 patch and a 0/1 mask, with exact alpha 0 outside the mask."""

from dataclasses import dataclass

from contexts.raster.application.geo_0501_leitura_de_geotiff import MAX_BANDS, MAX_DIMENSION
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import MAX_WINDOW_SAMPLES
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import MAX_PIXEL_INDEX
from contexts.raster.domain.geospatial_reference import (
    AlphaLeakError,
    InvalidFeatherError,
    InvalidOverlayMaskError,
    MaskDimensionMismatchError,
)

# Alpha step is 255 / (feather + 1); 255 keeps every in-mask pixel at alpha >= 1.
MAX_FEATHER_PIXELS = 255
ALPHA_OPAQUE = 255
SUPPORTED_BANDS = (1, 3)  # 1 = grayscale replicated to RGB, 3 = RGB


@dataclass(frozen=True)
class AlphaOverlay:
    width: int
    height: int
    feather: int
    rgba: bytes  # row-major, interleaved R, G, B, A, uint8


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_feather(feather: int) -> None:
    if not _is_int(feather) or not 0 <= feather <= MAX_FEATHER_PIXELS:
        raise InvalidFeatherError(f"feather must be an integer in [0, {MAX_FEATHER_PIXELS}]")


def _check_inputs(
    patch: bytes | bytearray, bands: int, height: int, width: int, mask: bytes | bytearray
) -> None:
    if not all(_is_int(v) for v in (bands, height, width)):
        raise InvalidOverlayMaskError("bands, height and width must be integers")
    if bands not in SUPPORTED_BANDS or bands > MAX_BANDS:
        raise InvalidOverlayMaskError("patch must have 1 or 3 bands")
    if not 1 <= height <= MAX_DIMENSION or not 1 <= width <= MAX_DIMENSION:
        raise InvalidOverlayMaskError("height and width must be in [1, MAX_DIMENSION]")
    pixels = height * width
    if pixels > MAX_PIXEL_INDEX or pixels * bands > MAX_WINDOW_SAMPLES:
        raise InvalidOverlayMaskError("patch exceeds the sample budget")
    if not isinstance(patch, (bytes, bytearray)) or not isinstance(mask, (bytes, bytearray)):
        raise InvalidOverlayMaskError("patch and mask must be bytes or bytearray")
    if len(patch) != bands * pixels:
        raise InvalidOverlayMaskError("patch length must be bands * height * width")
    if len(mask) != pixels:
        raise MaskDimensionMismatchError("mask must have height * width entries")
    if mask.count(0) + mask.count(1) != pixels:
        raise InvalidOverlayMaskError("mask values must be 0 or 1")


def _depth_in_mask(mask: bytes | bytearray, height: int, width: int) -> list[int]:
    """L1 distance to the nearest outside pixel (0 outside). The image border is not an edge."""
    inf = height + width + MAX_FEATHER_PIXELS + 2
    depth = [0 if mask[i] == 0 else inf for i in range(height * width)]
    for r in range(height):
        for c in range(width):
            i = r * width + c
            if depth[i]:
                up = depth[i - width] + 1 if r else inf
                left = depth[i - 1] + 1 if c else inf
                depth[i] = min(depth[i], up, left)
    for r in range(height - 1, -1, -1):
        for c in range(width - 1, -1, -1):
            i = r * width + c
            if depth[i]:
                down = depth[i + width] + 1 if r < height - 1 else inf
                right = depth[i + 1] + 1 if c < width - 1 else inf
                depth[i] = min(depth[i], down, right)
    return depth


def verify_no_alpha_leak(
    rgba: bytes | bytearray, mask: bytes | bytearray, height: int, width: int
) -> None:
    """Raise AlphaLeakError if any pixel outside the mask has alpha > 0."""
    if len(mask) != height * width or len(rgba) != 4 * height * width:
        raise MaskDimensionMismatchError("rgba and mask sizes do not match height * width")
    alpha = rgba[3::4]
    for i, inside in enumerate(mask):
        if not inside and alpha[i] != 0:
            raise AlphaLeakError(f"alpha leak outside the mask at pixel index {i}")


def generate_alpha_overlay(
    patch: bytes | bytearray,
    bands: int,
    height: int,
    width: int,
    mask: bytes | bytearray,
    feather: int = 0,
) -> AlphaOverlay:
    """Return RGBA: alpha 0 outside the mask, a ramp 0 -> 255 inside it over `feather` pixels.

    Inside pixels at depth d (d = 1 on the mask edge) get alpha 255 when d > feather,
    otherwise round(255 * d / (feather + 1)). feather = 0 gives a hard edge.
    The input patch and mask are never modified; leak validation runs before returning.
    """
    _check_feather(feather)
    _check_inputs(patch, bands, height, width, mask)
    pixels = height * width
    depth = _depth_in_mask(mask, height, width)
    step = feather + 1
    out = bytearray(4 * pixels)
    for i in range(pixels):
        for b in range(3):
            out[4 * i + b] = patch[(b if bands == 3 else 0) * pixels + i]
        d = depth[i]
        ramp = (2 * ALPHA_OPAQUE * d + step) // (2 * step)
        out[4 * i + 3] = ALPHA_OPAQUE if d > feather else ramp
    verify_no_alpha_leak(out, mask, height, width)
    return AlphaOverlay(width=width, height=height, feather=feather, rgba=bytes(out))
