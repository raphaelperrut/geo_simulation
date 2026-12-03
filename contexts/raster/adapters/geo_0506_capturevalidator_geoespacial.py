"""pyproj adapter for CaptureValidator, with a bounded cache of canonical CRS pairs."""

from functools import lru_cache

from pyproj import CRS, Transformer
from pyproj.exceptions import ProjError

from contexts.raster.adapters.geo_0503_conversao_pixel_coordenada import PyprojCrsTransform
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import CrsTransform
from contexts.raster.application.geo_0506_capturevalidator_geoespacial import CaptureCrs
from contexts.raster.domain.geospatial_reference import CrsTransformError, InvalidCaptureCrsError

TRANSFORMER_CACHE_SIZE = 32


@lru_cache(maxsize=TRANSFORMER_CACHE_SIZE)
def _transformer(src_crs: str, dst_crs: str) -> PyprojCrsTransform:
    try:
        # Preserve unwrapped longitude where PROJ supports it for dateline checks.
        transformer = Transformer.from_crs(src_crs, dst_crs, always_xy=True, force_over=True)
    except (ProjError, ValueError, TypeError, OverflowError):
        pass
    else:
        return PyprojCrsTransform(transformer)
    raise CrsTransformError("capture CRS transformation failed")


class PyprojCaptureCrs(CaptureCrs):
    def canonicalize(self, crs: str) -> str:
        if isinstance(crs, str) and crs.strip() and "\x00" not in crs:
            try:
                # Parse first so malformed WKT never reaches Transformer.from_crs.
                parsed = CRS.from_user_input(crs)
                authority = parsed.to_authority(min_confidence=100)
                return f"{authority[0]}:{authority[1]}" if authority else parsed.to_wkt()
            except (ProjError, ValueError, TypeError, OverflowError):
                pass
        raise InvalidCaptureCrsError("invalid capture CRS")

    def __call__(self, source_crs: str, target_crs: str) -> CrsTransform:
        return _transformer(source_crs, target_crs)
