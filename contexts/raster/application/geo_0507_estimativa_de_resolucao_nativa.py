"""Assess whether a raster's native pixel size supports the requested resolution."""

import math
from dataclasses import dataclass
from typing import Literal, Protocol

from contexts.raster.domain.geospatial_reference import (
    CoordinateConversionError,
    GridSpec,
    InvalidResolutionError,
)

# Allow a request up to one part per million finer than the native resolution.
RESOLUTION_COMPARISON_TOLERANCE = 1e-6

AlertLevel = Literal["WARNING"]
ALERT_LEVEL_WARNING: AlertLevel = "WARNING"


@dataclass(frozen=True)
class ResolutionAlert:
    level: AlertLevel
    message: str
    requested_resolution: float
    native_resolution: float


@dataclass(frozen=True)
class ResolutionAssessment:
    native_resolution_x: float  # metres
    native_resolution_y: float  # metres
    native_resolution: float  # metres, coarsest axis
    requested_resolution: float  # metres
    crs: str
    is_geographic: bool
    compatible: bool
    alert: ResolutionAlert | None


class CrsMetrics(Protocol):
    """Measure the absolute affine pixel scales in metres.

    Geographic grids are measured geodesically at their midpoint. Implementations
    report malformed grids and unknown CRS identifiers with domain errors.
    """

    def __call__(self, grid: GridSpec, /) -> tuple[float, float, bool]:
        """Return the x and y pixel sizes and whether the CRS is geographic."""
        ...


def _validate_requested(requested: float) -> float:
    if (
        isinstance(requested, bool)
        or not isinstance(requested, (int, float))
        or not math.isfinite(requested)
        or requested <= 0
    ):
        raise InvalidResolutionError("requested resolution must be a finite number > 0")
    return float(requested)


def estimate_native_resolution(
    grid: GridSpec, requested_resolution: float, metrics: CrsMetrics
) -> ResolutionAssessment:
    requested = _validate_requested(requested_resolution)
    res_x, res_y, geographic = metrics(grid)
    if not (math.isfinite(res_x) and math.isfinite(res_y)) or res_x <= 0 or res_y <= 0:
        raise CoordinateConversionError("native resolution could not be estimated")

    # The coarsest axis limits the detail the source can offer.
    native = max(res_x, res_y)
    tolerance = native * RESOLUTION_COMPARISON_TOLERANCE
    compatible = requested >= native - tolerance
    alert = None
    if not compatible:
        alert = ResolutionAlert(
            level=ALERT_LEVEL_WARNING,
            message=(
                f"requested resolution {requested:g} m is finer than the source "
                f"native resolution {native:g} m"
            ),
            requested_resolution=requested,
            native_resolution=native,
        )
    return ResolutionAssessment(
        native_resolution_x=res_x,
        native_resolution_y=res_y,
        native_resolution=native,
        requested_resolution=requested,
        crs=grid.crs,
        is_geographic=geographic,
        compatible=compatible,
        alert=alert,
    )
