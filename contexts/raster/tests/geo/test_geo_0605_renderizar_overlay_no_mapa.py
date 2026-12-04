"""Shared GEO-0605 rendering vectors for Python and the web map."""

import json
from pathlib import Path

import pytest

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    TILE_CRS,
    TILE_SIZE,
    TileAddress,
)
from contexts.raster.application.geo_0605_renderizar_overlay_no_mapa import (
    clamp_opacity,
    overlay_tile_template,
    render_order,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidOverlayIdError,
    InvalidOverlayOpacityError,
    OverlayRenderError,
)

pytestmark = pytest.mark.geo

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = json.loads((ROOT / "tests/fixtures/geo/geo-0605/manifest.json").read_text("utf-8"))
PROJECT = MANIFEST["project_id"]
OVERLAY = MANIFEST["overlay_id"]


def test_route_template_and_xyz_grid() -> None:
    template = overlay_tile_template(PROJECT, OVERLAY)
    assert template == MANIFEST["default_template"]
    assert (
        overlay_tile_template(PROJECT, OVERLAY, prefix=MANIFEST["configured_prefix"])
        == MANIFEST["configured_template"]
    )
    address = TileAddress(**MANIFEST["tile"])
    assert template.format(z=address.z, x=address.x, y=address.y) == MANIFEST["tile_url"]
    assert MANIFEST["tile_size"] == TILE_SIZE
    assert MANIFEST["crs"] == TILE_CRS


@pytest.mark.parametrize("invalid", MANIFEST["invalid_ids"])
def test_rejects_noncanonical_ids(invalid: str) -> None:
    with pytest.raises(OverlayRenderError):
        overlay_tile_template(invalid, OVERLAY)
    with pytest.raises(InvalidOverlayIdError):
        overlay_tile_template(PROJECT, invalid)


@pytest.mark.parametrize("prefix", MANIFEST["invalid_prefixes"])
def test_rejects_unsafe_prefix(prefix: str) -> None:
    with pytest.raises(OverlayRenderError):
        overlay_tile_template(PROJECT, OVERLAY, prefix=prefix)


@pytest.mark.parametrize(("opacity", "expected"), MANIFEST["opacities"])
def test_opacity_clamp(opacity: float, expected: float) -> None:
    assert clamp_opacity(opacity) == expected


@pytest.mark.parametrize("opacity", MANIFEST["non_finite_opacities"])
def test_rejects_nonfinite_opacity(opacity: str) -> None:
    with pytest.raises(InvalidOverlayOpacityError):
        clamp_opacity(float(opacity))


def test_render_order_groups_base_below_overlays() -> None:
    layers = [tuple(layer) for layer in MANIFEST["layers"]]
    assert render_order(layers) == tuple(MANIFEST["render_order"])
    assert render_order([("a", "overlay", 1), ("b", "overlay", 1)]) == ("a", "b")
