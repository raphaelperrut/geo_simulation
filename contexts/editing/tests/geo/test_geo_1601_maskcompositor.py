"""AC-GEO-1601-FR-01 (GEO_NUMERIC_FIXTURE): MaskCompositor on tiny synthetic rasters."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from contexts.editing.application.geo_1601_maskcompositor import (
    CompositionGeoreferenceMismatchError,
    CompositionSizeMismatchError,
    EmptyCompositionMaskError,
    GeoRaster,
    InvalidFeatherRadiusError,
    UnsupportedCompositionDtypeError,
    compose,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask, PatchGrid

pytestmark = pytest.mark.geo
_MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-1601/manifest.json"


@pytest.fixture
def spec() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    return data


@pytest.fixture
def grid(spec: dict[str, Any]) -> PatchGrid:
    g = spec["grid"]
    return PatchGrid(g["crs"], tuple(g["transform"]), g["width"], g["height"])


@pytest.fixture
def mask(spec: dict[str, Any]) -> Mask:
    rows = spec["mask_rows"]
    return Mask(len(rows[0]), len(rows), bytes(int(c) for r in rows for c in r))


def _raster(spec: dict[str, Any], grid: PatchGrid, value: int, **kw: Any) -> GeoRaster:
    data = np.full((3, grid.height, grid.width), value, dtype=np.uint8)
    # Distinct original content so byte preservation is observable.
    data += np.arange(grid.width, dtype=np.uint8)[None, None, :] if value == 10 else 0
    return GeoRaster(data, grid, metadata=spec["metadata"], **kw)


def test_hard_edge_uses_ai_inside_and_preserves_outside(
    spec: dict[str, Any], grid: PatchGrid, mask: Mask
) -> None:
    original, ai = _raster(spec, grid, 10), _raster(spec, grid, spec["ai_value"])
    out = compose(original, ai, mask)
    inside = np.frombuffer(mask.data, dtype=np.uint8).reshape(7, 7) == 1
    assert (out.data[:, inside] == spec["ai_value"]).all()
    assert out.data[:, ~inside].tobytes() == original.data[:, ~inside].tobytes()
    assert compose(original, ai, mask).data.tobytes() == out.data.tobytes()


def test_feather_ramps_inward_and_never_touches_outside(
    spec: dict[str, Any], grid: PatchGrid, mask: Mask
) -> None:
    original = GeoRaster(np.full((1, 7, 7), spec["original_value"], np.uint8), grid)
    ai = GeoRaster(np.full((1, 7, 7), spec["ai_value"], np.uint8), grid)
    out = compose(original, ai, mask, spec["feather_radius_px"])
    assert out.data[0, 3].tolist() == spec["expected_feather_row3"]
    assert out.data[0, 0].tolist() == [spec["original_value"]] * 7


def test_alpha_of_ai_output_scales_blend(spec: dict[str, Any], grid: PatchGrid, mask: Mask) -> None:
    data = np.full((2, 7, 7), 200, np.uint8)
    data[1] = spec["alpha_ai_value"]
    ai = GeoRaster(data, grid, alpha_band=1)
    base = np.full((2, 7, 7), 10, np.uint8)
    base[1] = 255
    out = compose(GeoRaster(base, grid, alpha_band=1), ai, mask)
    assert out.alpha_band == 1
    assert out.data[0, 3, 3] == 10 + round((200 - 10) * 128 / 255)
    assert out.data[1, 3, 3] == 128
    assert out.data[1, 0, 0] == 255


def test_georeference_and_metadata_preserved(
    spec: dict[str, Any], grid: PatchGrid, mask: Mask
) -> None:
    out = compose(_raster(spec, grid, 10), _raster(spec, grid, 200), mask, 1)
    assert out.grid == grid
    assert dict(out.metadata) == spec["metadata"]
    assert not out.data.flags.writeable


def test_uint16_and_float32(grid: PatchGrid, mask: Mask) -> None:
    for dtype, lo, hi in ((np.uint16, 1000, 60000), (np.float32, 0.25, 0.75)):
        o = GeoRaster(np.full((1, 7, 7), lo, dtype), grid)
        a = GeoRaster(np.full((1, 7, 7), hi, dtype), grid)
        out = compose(o, a, mask)
        assert out.data.dtype == np.dtype(dtype)
        assert out.data[0, 3, 3] == dtype(hi) and out.data[0, 0, 0] == dtype(lo)


def test_invalid_inputs_raise_clear_errors(
    spec: dict[str, Any], grid: PatchGrid, mask: Mask
) -> None:
    o, a = _raster(spec, grid, 10), _raster(spec, grid, 200)
    small = GeoRaster(np.zeros((3, 4, 4), np.uint8))
    with pytest.raises(CompositionSizeMismatchError):
        compose(o, small, mask)
    with pytest.raises(CompositionSizeMismatchError):
        compose(o, a, Mask(2, 2, bytes(4 * [1])))
    with pytest.raises(EmptyCompositionMaskError):
        compose(o, a, Mask(7, 7, bytes(49)))
    with pytest.raises(UnsupportedCompositionDtypeError):
        GeoRaster(np.zeros((1, 7, 7), np.float64))
    with pytest.raises(UnsupportedCompositionDtypeError):
        GeoRaster(np.zeros((1, 7, 7), np.int16))
    for bad in (-1, 257, 1.5, True):
        with pytest.raises(InvalidFeatherRadiusError):
            compose(o, a, mask, bad)  # type: ignore[arg-type]
    other = PatchGrid("EPSG:31983", (2, 0, 380010, 0, -3, 7400000), 7, 7)
    with pytest.raises(CompositionGeoreferenceMismatchError):
        compose(o, _raster(spec, other, 200), mask)
