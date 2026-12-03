"""DEP003 check for the GEO-0604 application module."""

import ast
from pathlib import Path

import pytest

from contexts.raster.application import geo_0604_cortar_overlay_em_tiles_xyz

pytestmark = pytest.mark.geo


def test_application_does_not_import_raster_engines_or_other_contexts() -> None:
    tree = ast.parse(Path(geo_0604_cortar_overlay_em_tiles_xyz.__file__ or "").read_text("utf-8"))
    forbidden = {"numpy", "rasterio", "pyproj", "cv2", "PIL", "boto3"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name.split(".")[0] not in forbidden for alias in node.names)
            assert all(not alias.name.startswith("contexts.storage") for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden
            assert not node.module.startswith("contexts.storage")
