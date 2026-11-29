"""GEO-0302 numeric tests; the manifest is generated from the module under test.

Regenerate with: python contexts/projects/tests/geo/test_geo_0302_integrar_mapa.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pytest

from contexts.projects.application.geo_0302_integrar_mapa import (
    EARTH_CIRCUMFERENCE_M,
    format_coordinates,
    format_distance,
    nice_distance_m,
    resolution_m_per_px,
    scale_bar,
    wrap_longitude,
)

pytestmark = pytest.mark.geo

MANIFEST = Path(__file__).parents[4] / "tests/fixtures/geo/geo-0302/manifest.json"
RESOLUTION_INPUTS = [(0.0, 0.0), (3.0, -15.0), (5.5, 45.0), (10.0, 60.0), (16.0, -23.5)]
SCALE_INPUTS = [0.5, 3.0, 76.4, 610.0, 4891.3, 39135.7]
COORD_INPUTS = [
    (-46.633309, -23.550520),
    (0.123456789, 0.987654321),
    (190.25, 12.5),
    (-181.5, -45.75),
    (179.999994, 89.999996),
]


def build_manifest() -> dict[str, Any]:
    bars = []
    for resolution in SCALE_INPUTS:
        bar = scale_bar(resolution)
        bars.append(
            {
                "resolution": resolution,
                "distance_m": bar.distance_m,
                "width_px": bar.width_px,
                "label": bar.label,
            }
        )
    return {
        "earth_circumference_m": EARTH_CIRCUMFERENCE_M,
        "tile_size_px": 512,
        "max_bar_width_px": 100,
        "relative_tolerance": 1e-9,
        "resolutions": [
            {"zoom": z, "latitude": lat, "meters_per_pixel": resolution_m_per_px(z, lat)}
            for z, lat in RESOLUTION_INPUTS
        ],
        "scale_bars": bars,
        "coordinates": [
            {"lon": lon, "lat": lat, "text": format_coordinates(lon, lat)}
            for lon, lat in COORD_INPUTS
        ],
    }


def test_manifest_matches_generator() -> None:
    assert json.loads(MANIFEST.read_text(encoding="utf-8")) == build_manifest()


def test_resolution_matches_formula_and_halves_per_zoom() -> None:
    assert resolution_m_per_px(0.0, 0.0) == pytest.approx(78271.51696402048)
    assert resolution_m_per_px(4.0, 0.0) == pytest.approx(resolution_m_per_px(3.0, 0.0) / 2)
    assert resolution_m_per_px(3.0, 60.0) == pytest.approx(resolution_m_per_px(3.0, 0.0) * 0.5)
    assert resolution_m_per_px(2.0, 90.0) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("zoom, lat", [(math.nan, 0.0), (1.0, math.inf), (1.0, 91.0)])
def test_resolution_rejects_invalid_input(zoom: float, lat: float) -> None:
    with pytest.raises(ValueError):
        resolution_m_per_px(zoom, lat)


def test_scale_bar_is_round_and_fits() -> None:
    for resolution in SCALE_INPUTS:
        bar = scale_bar(resolution)
        assert bar.width_px <= 100.0 + 1e-9
        assert bar.width_px > 100.0 / 2.5
        mantissa = bar.distance_m / 10.0 ** math.floor(math.log10(bar.distance_m))
        assert round(mantissa, 9) in (1.0, 2.0, 5.0)


@pytest.mark.parametrize(
    "limit, expected",
    [(120.0, 100.0), (260.0, 200.0), (999.0, 500.0), (0.7, 0.5), (1000.0, 1000.0)],
)
def test_nice_distance(limit: float, expected: float) -> None:
    assert nice_distance_m(limit) == pytest.approx(expected)


def test_labels_use_metres_and_kilometres() -> None:
    assert format_distance(500.0) == "500 m"
    assert format_distance(2000.0) == "2 km"
    assert format_distance(0.5) == "0.5 m"


@pytest.mark.parametrize("value", [0.0, -1.0, math.nan, math.inf])
def test_scale_inputs_must_be_positive_finite(value: float) -> None:
    with pytest.raises(ValueError):
        scale_bar(value)
    with pytest.raises(ValueError):
        nice_distance_m(value)


def test_coordinates_have_five_decimals_and_wrap_longitude() -> None:
    assert format_coordinates(-46.633309, -23.55052) == "-46.63331, -23.55052"
    assert wrap_longitude(190.0) == -170.0
    assert wrap_longitude(180.0) == -180.0
    assert format_coordinates(190.25, 12.5) == "-169.75000, 12.50000"


if __name__ == "__main__":
    MANIFEST.write_text(json.dumps(build_manifest(), indent=2) + "\n", encoding="utf-8")
