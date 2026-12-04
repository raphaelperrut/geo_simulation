"""GEO-0605 rules for rendering a GEO-0604 overlay above the map base."""

import re
from collections.abc import Iterable
from math import isfinite
from typing import Literal

from contexts.raster.domain.geospatial_reference import (
    InvalidOverlayIdError,
    InvalidOverlayOpacityError,
    OverlayRenderError,
)

_UUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
_PREFIX = r"(?:/[a-zA-Z0-9_-]+)*"
LayerKind = Literal["base", "overlay"]


def overlay_tile_template(project_id: str, overlay_id: str, *, prefix: str = "/v1") -> str:
    """Build a same-origin XYZ template using a prefix supplied by deployment config."""
    if re.fullmatch(_UUID, project_id) is None:
        raise OverlayRenderError("project_id deve ser um UUID canônico")
    if re.fullmatch(_UUID, overlay_id) is None:
        raise InvalidOverlayIdError("overlay_id deve ser um UUID canônico")
    if re.fullmatch(_PREFIX, prefix) is None:
        raise OverlayRenderError("prefixo da API inválido")
    return f"{prefix}/projects/{project_id}/overlays/{overlay_id}/tiles/{{z}}/{{x}}/{{y}}.png"


def clamp_opacity(value: float) -> float:
    if not isfinite(value):
        raise InvalidOverlayOpacityError("opacidade deve ser finita")
    return min(1.0, max(0.0, value))


def render_order(layers: Iterable[tuple[str, LayerKind, int]]) -> tuple[str, ...]:
    """Return IDs bottom-to-top, keeping equal positions stable."""
    return tuple(
        layer_id
        for layer_id, _, _ in sorted(layers, key=lambda layer: (layer[1] == "overlay", layer[2]))
    )
