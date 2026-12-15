"""Numeric oracles for GEO-1603, exercising the GEO-0604 renderer through the COG decoder."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from rasterio.enums import ColorInterp  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]
from rasterio.shutil import copy  # type: ignore[import-untyped]
from rasterio.transform import Affine  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_1603_publicar_overlay_tiles import cut_cog
from contexts.raster.domain.geospatial_reference import OverlayTilingError

pytestmark = pytest.mark.geo

MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-1603/manifest.json"
ORACLE = json.loads(MANIFEST.read_text())


def make_cog(**overrides: Any) -> bytes:
    options = {
        "height": ORACLE["height"],
        "width": ORACLE["width"],
        "crs": ORACLE["crs"],
        "transform": Affine(*ORACLE["transform"]),
        "nodata": ORACLE["nodata"],
    } | overrides
    rgba = np.zeros((4, options["height"], options["width"]), dtype="uint8")
    rgba[:, 0, 0] = ORACLE["visible_rgba"]
    with MemoryFile() as source, MemoryFile() as cog:
        with source.open(driver="GTiff", count=4, dtype="uint8", **options) as dataset:
            dataset.colorinterp = (
                ColorInterp.red,
                ColorInterp.green,
                ColorInterp.blue,
                ColorInterp.alpha,
            )
            dataset.write(rgba)
        copy(source.name, cog.name, driver="COG", COMPRESS="DEFLATE")
        return bytes(cog.read())


def test_crs_grid_bounds_alpha_nodata_and_xyz_png() -> None:
    grid, tiles = cut_cog(make_cog())
    assert grid.crs == ORACLE["crs"]
    assert grid.transform == pytest.approx(
        ORACLE["transform"], rel=0, abs=ORACLE["absolute_tolerance_m"]
    )
    assert grid.bounds == pytest.approx(ORACLE["bounds"], rel=0, abs=ORACLE["absolute_tolerance_m"])
    assert grid.nodata == ORACLE["nodata"]
    ((z, x, y, png),) = tiles
    assert [z, x, y] == ORACLE["tile"]
    with MemoryFile(png) as mem, mem.open(driver="PNG") as tile:
        assert (tile.height, tile.width) == (ORACLE["tile_size"],) * 2
        pixels = tile.read()
        for sample in ["inside_yx", "alpha_nodata_yx", "outside_yx"]:
            row, col = ORACLE["samples"][sample]
            expected = "visible_rgba" if sample == "inside_yx" else "nodata_rgba"
            assert list(pixels[:, row, col]) == ORACLE[expected]


@pytest.mark.parametrize(
    "overrides",
    [
        {"crs": "EPSG:4326"},
        {"transform": Affine(0, 0, 1, 0, -1, 1)},  # empty horizontal bounds
        {"transform": Affine(2, 1, 0, 0, -2, 4)},  # rotated grid
        {"transform": Affine(2, 0, 20037509, 0, -2, 4)},  # outside the world
        {"nodata": 255},
        {"width": 2049},  # GEO-0604 bound + 1
    ],
)
def test_invalid_grid_is_rejected(overrides: dict[str, Any]) -> None:
    with pytest.raises(OverlayTilingError):
        cut_cog(make_cog(**overrides))
