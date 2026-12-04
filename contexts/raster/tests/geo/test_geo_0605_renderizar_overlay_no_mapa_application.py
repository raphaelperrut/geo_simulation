"""DEP003 check for the GEO-0605 application module."""

import ast
import sys
from pathlib import Path

import pytest

from contexts.raster.application import geo_0605_renderizar_overlay_no_mapa

pytestmark = pytest.mark.geo


def test_application_imports_only_stdlib_and_raster() -> None:
    source = Path(geo_0605_renderizar_overlay_no_mapa.__file__ or "").read_text("utf-8")
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules = [node.module]
        else:
            continue
        for module in modules:
            assert module.split(".")[0] in sys.stdlib_module_names or module.startswith(
                "contexts.raster."
            )
