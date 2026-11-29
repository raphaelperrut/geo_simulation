"""Generate and verify the GEO-0303 oracle shared with the frontend."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from contexts.catalog.application.geo_0303_adicionar_google_satellite_como_camada_padrao import (
    parse_satellite_url,
    satellite_layer,
)

pytestmark = pytest.mark.geo

_MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0303/manifest.json"
_URL = "https://tiles.example.com/{z}/{x}/{y}.png"
_INPUTS = (
    _URL,
    f"  {_URL}?key=example  ",
    "HTTPS://tiles.example.com:8443/tiles?z={z}&x={x}&y={y}",
    None,
    False,
    "",
    "http://tiles.example.com/{z}/{x}/{y}.png",
    "//tiles.example.com/{z}/{x}/{y}.png",
    "javascript:{z}{x}{y}",
    "data:text/plain,{z}{x}{y}",
    "https://user:password@tiles.example.com/{z}/{x}/{y}.png",
    "https://user@tiles.example.com/{z}/{x}/{y}.png",
    "https://@tiles.example.com/{z}/{x}/{y}.png",
    "https://tiles.example.com/{z}/{x}.png",
    "https://tiles.example.com/{z}/{y}.png",
    "https://tiles.example.com/{x}/{y}.png",
    "https://{z}.example.com/{x}/{y}.png",
    "https:///tiles.example.com/{z}/{x}/{y}.png",
    "https://tiles.example.com:65536/{z}/{x}/{y}.png",
    "https://tiles.example.com\\{z}/{x}/{y}.png",
    "https://tiles.example.com/tile.png#{z}{x}{y}",
)


def _oracle() -> dict[str, object]:
    return {
        "relative_tolerance": 1e-9,
        "configured": asdict(satellite_layer(_URL)),
        "unconfigured": asdict(satellite_layer(None)),
        "cases": [{"input": value, "template": parse_satellite_url(value)} for value in _INPUTS],
    }


def test_generated_oracle() -> None:
    assert json.loads(_MANIFEST.read_text(encoding="utf-8")) == _oracle()


@pytest.mark.parametrize("value", _INPUTS[:3])
def test_https_xyz_is_view_only(value: object) -> None:
    assert isinstance(value, str)
    assert parse_satellite_url(value) == value.strip()
    layer = satellite_layer(value)
    assert layer.visivel and layer.indisponibilidade is None
    assert layer.tipo == "base" and layer.policy == "VIEW_ONLY"


@pytest.mark.parametrize("value", _INPUTS[3:])
def test_invalid_configuration_cannot_activate_layer(value: object) -> None:
    assert parse_satellite_url(value) is None
    layer = satellite_layer(value)
    assert not layer.visivel
    assert layer.indisponibilidade == "Não configurada: defina NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL"


if __name__ == "__main__":
    _MANIFEST.write_text(
        json.dumps(_oracle(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
