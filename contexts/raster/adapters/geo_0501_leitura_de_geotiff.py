"""GEO-0501 adapter: read-only rasterio/GDAL I/O for GeoTIFF reading.

Wraps rasterio and re-raises only domain exceptions; no RasterioIOError/CPLE_*,
path or stack leaks to the caller.
"""

import os
from typing import Any

import rasterio  # type: ignore[import-untyped]
from rasterio.enums import Resampling  # type: ignore[import-untyped]

from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    GeoTiffReadResult,
    PreviewBand,
    extract_geotiff,
    safe_path,
)
from contexts.raster.domain.geospatial_reference import GeoTiffReadError, InvalidGeoTiffError


class RasterioGeoTiffSource:
    """GeoTiffSource port implementation over an open (read-only) rasterio dataset."""

    def __init__(self, src: Any) -> None:
        self._src = src
        self.driver = str(src.driver)
        self.width = int(src.width)
        self.height = int(src.height)
        self.count = int(src.count)
        self.dtype = str(src.dtypes[0]) if self.count >= 1 else ""
        self.crs = src.crs.to_string() if src.crs is not None else None
        t = src.transform
        self.transform = (t.a, t.b, t.c, t.d, t.e, t.f)
        self.nodata = src.nodata
        self.overview_factors = tuple(int(f) for f in src.overviews(1)) if self.count >= 1 else ()

    def read_preview(self, bands: int, out_height: int, out_width: int) -> tuple[PreviewBand, ...]:
        data = self._src.read(
            list(range(1, bands + 1)),
            out_shape=(bands, out_height, out_width),
            resampling=Resampling.nearest,
        )
        return tuple(tuple(tuple(float(v) for v in row) for row in band) for band in data)


def read_geotiff(path: str | os.PathLike[str]) -> GeoTiffReadResult:
    """Read GeoTIFF metadata and a reduced preview; raises only GeoTiffReadError subclasses."""
    real = safe_path(path)
    try:
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_UNSAFESSL="NO",
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".none",
                GDAL_PAM_ENABLED="NO",
            ),
            rasterio.open(real, "r") as src,
        ):
            return extract_geotiff(RasterioGeoTiffSource(src))
    except GeoTiffReadError:
        raise
    except Exception as exc:  # rasterio/GDAL/numpy errors never leak
        raise InvalidGeoTiffError("invalid GeoTIFF") from exc
