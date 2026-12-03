"""DEP003 checks for the application modules touched by GEO-0508."""

import ast
from pathlib import Path
from types import ModuleType

import pytest

from contexts.raster.application import (
    geo_0505_escrita_de_geotiff_composto,
    geo_0508_pixel_budget_e_tamanho_adaptativo_de_patch,
)

pytestmark = pytest.mark.geo


@pytest.mark.parametrize(
    "module",
    [geo_0508_pixel_budget_e_tamanho_adaptativo_de_patch, geo_0505_escrita_de_geotiff_composto],
)
def test_application_does_not_import_raster_engines(module: ModuleType) -> None:
    tree = ast.parse(Path(module.__file__ or "").read_text(encoding="utf-8"))
    forbidden = {"numpy", "rasterio", "pyproj"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name.split(".")[0] not in forbidden for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden
