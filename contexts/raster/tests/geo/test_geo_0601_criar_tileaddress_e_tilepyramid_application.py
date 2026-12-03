"""DEP003 check for the GEO-0601 application module."""

import ast
from pathlib import Path

import pytest

from contexts.raster.application import geo_0601_criar_tileaddress_e_tilepyramid as module

pytestmark = pytest.mark.geo


def test_application_does_not_import_raster_engines() -> None:
    tree = ast.parse(Path(module.__file__ or "").read_text(encoding="utf-8"))
    forbidden = {"numpy", "rasterio", "pyproj"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name.split(".")[0] not in forbidden for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden
