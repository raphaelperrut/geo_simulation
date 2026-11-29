"""GEO-0302 pure map maths: ground resolution, scale bar and coordinate text.

Pure functions only (no I/O, no imports from other contexts). The TypeScript
presentation adapter implements the same formulas and is checked against the
fixture generated from this module (tests/fixtures/geo/geo-0302/manifest.json).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_CIRCUMFERENCE_M = 40075016.68557849
TILE_SIZE_PX = 512
DEFAULT_MAX_BAR_WIDTH_PX = 100.0
COORDINATE_DECIMALS = 5
CRS_LABEL = "EPSG:4326"
NO_CURSOR_TEXT = "—"
_NICE_MANTISSAS = (10.0, 5.0, 2.0, 1.0)


@dataclass(frozen=True)
class ScaleBar:
    distance_m: float
    width_px: float
    label: str


def resolution_m_per_px(zoom: float, latitude_deg: float) -> float:
    """Metres per CSS pixel for 512 px tiles at the given zoom and latitude."""
    if not math.isfinite(zoom) or not math.isfinite(latitude_deg):
        raise ValueError("zoom and latitude must be finite")
    if abs(latitude_deg) > 90.0:
        raise ValueError("latitude must be within [-90, 90]")
    equator: float = EARTH_CIRCUMFERENCE_M / (TILE_SIZE_PX * 2.0**zoom)
    return equator * math.cos(math.radians(latitude_deg))


def format_distance(distance_m: float) -> str:
    """Human label in pt-BR style: metres below 1 km, kilometres from 1 km."""
    if distance_m >= 1000.0:
        return f"{_trim(distance_m / 1000.0)} km"
    return f"{_trim(distance_m)} m"


def _trim(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"


def nice_distance_m(max_distance_m: float) -> float:
    """Largest 'round' distance (1, 2 or 5 x 10^n) not above max_distance_m."""
    if not math.isfinite(max_distance_m) or max_distance_m <= 0.0:
        raise ValueError("max_distance_m must be a positive finite number")
    exponent = math.floor(math.log10(max_distance_m))
    magnitude = 10.0**exponent
    ratio = max_distance_m / magnitude
    for mantissa in _NICE_MANTISSAS:
        if ratio >= mantissa:
            return mantissa * magnitude
    return magnitude


def scale_bar(resolution: float, max_width_px: float = DEFAULT_MAX_BAR_WIDTH_PX) -> ScaleBar:
    """Scale bar whose width never exceeds max_width_px."""
    if not math.isfinite(resolution) or resolution <= 0.0:
        raise ValueError("resolution must be a positive finite number")
    distance = nice_distance_m(resolution * max_width_px)
    return ScaleBar(distance, distance / resolution, format_distance(distance))


def wrap_longitude(longitude_deg: float) -> float:
    """Wrap a longitude into [-180, 180)."""
    return (longitude_deg + 180.0) % 360.0 - 180.0


def format_coordinates(longitude_deg: float, latitude_deg: float) -> str:
    """'lon, lat' with 5 decimals (EPSG:4326 order is shown as lon, lat)."""
    lon = wrap_longitude(longitude_deg)
    return f"{lon:.{COORDINATE_DECIMALS}f}, {latitude_deg:.{COORDINATE_DECIMALS}f}"
