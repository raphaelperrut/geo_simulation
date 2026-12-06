"""Web Mercator implementation of the Editing selection transform port."""

from math import asinh, isfinite, radians, tan

from contexts.editing.domain.geo_0701_selecao_e_mascara import SelectionCrsTransformError
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    EARTH_RADIUS_M,
    MAX_LATITUDE,
)


class WebMercatorTransform:
    """Project EPSG:4326 longitude and latitude to EPSG:3857 metres."""

    def to_patch_crs(self, lon: float, lat: float) -> tuple[float, float]:
        if not (isfinite(lon) and isfinite(lat)) or abs(lat) > MAX_LATITUDE:
            raise SelectionCrsTransformError("coordinates are outside the Web Mercator domain")

        x = EARTH_RADIUS_M * radians(lon)
        if not isfinite(x):
            raise SelectionCrsTransformError("projected longitude is not finite")
        return x, EARTH_RADIUS_M * asinh(tan(radians(lat)))
