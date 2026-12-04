"""pyproj implementation of the GEO-0701 SelectionCrsTransform port."""

import re
from math import isfinite

from pyproj import Transformer

from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAP_CRS,
    SelectionCrsTransformError,
)

_EPSG = re.compile(r"EPSG:[1-9][0-9]{3,5}")


class PyprojSelectionCrsTransform:
    def __init__(self, transformer: Transformer) -> None:
        self._transformer = transformer

    def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
        if not (isfinite(lon) and isfinite(lat)):
            raise SelectionCrsTransformError("CRS transformation failed")
        result = (float("nan"), float("nan"))
        try:
            out_x, out_y = self._transformer.transform(lon, lat, errcheck=True)
            result = (float(out_x), float(out_y))
        except Exception:
            pass
        if isfinite(result[0]) and isfinite(result[1]):
            return result
        # Raised outside the handler: no engine message, __cause__ or __context__.
        raise SelectionCrsTransformError("CRS transformation failed")


def pyproj_selection_crs_transform(patch_crs: str) -> PyprojSelectionCrsTransform:
    """Build the EPSG:4326 -> ``patch_crs`` transform (always_xy: lon/lat order)."""
    transformer: Transformer | None = None
    if isinstance(patch_crs, str) and _EPSG.fullmatch(patch_crs) is not None:
        try:
            transformer = Transformer.from_crs(MAP_CRS, patch_crs, always_xy=True)
        except Exception:
            transformer = None
    if transformer is None:
        raise SelectionCrsTransformError("CRS transformation failed")
    return PyprojSelectionCrsTransform(transformer)
