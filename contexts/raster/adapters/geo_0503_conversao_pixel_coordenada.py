"""pyproj implementation of the GEO-0503 CRS transformation ports."""

from math import isfinite

from pyproj import Transformer
from pyproj.exceptions import CRSError

from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    Coordinate,
    CrsTransform,
)
from contexts.raster.domain.geospatial_reference import (
    CoordinateConversionError,
    CrsTransformError,
    InvalidCoordinateError,
    UnknownCrsError,
)


class PyprojCrsTransform:
    def __init__(self, transformer: Transformer) -> None:
        self._transformer = transformer

    def transform(self, x: float, y: float) -> Coordinate:
        if not (isfinite(x) and isfinite(y)):
            raise InvalidCoordinateError("coordinate must be a finite number")

        try:
            out_x, out_y = self._transformer.transform(x, y, errcheck=True)
            result = (float(out_x), float(out_y))
        except Exception:
            pass
        else:
            if isfinite(result[0]) and isfinite(result[1]):
                return result
        # Raise outside the handler so the pyproj exception is not retained.
        raise CrsTransformError("CRS transformation failed")


def pyproj_crs_transform_factory(source_crs: str, target_crs: str) -> CrsTransform:
    error: CoordinateConversionError
    try:
        transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)
    except CRSError:
        error = UnknownCrsError("unknown CRS")
    except Exception:
        error = CrsTransformError("CRS transformation failed")
    else:
        return PyprojCrsTransform(transformer)
    raise error
