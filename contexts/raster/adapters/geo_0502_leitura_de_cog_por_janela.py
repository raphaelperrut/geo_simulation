"""GEO-0502 adapter: read-only rasterio window read over a local GeoTIFF/COG.

Re-raises only domain exceptions; no RasterioIOError/CPLE_*, path or stack leaks.
"""

import os
from typing import Any

import rasterio  # type: ignore[import-untyped]
from rasterio.windows import Window  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0501_leitura_de_geotiff import RasterioGeoTiffSource
from contexts.raster.application.geo_0501_leitura_de_geotiff import PreviewBand, safe_path
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import (
    WindowReadResult,
    check_window_arguments,
    read_window_from_source,
)
from contexts.raster.domain.geospatial_reference import (
    GeoTiffReadError,
    InvalidGeoTiffError,
    WindowReadError,
)


class RasterioWindowSource(RasterioGeoTiffSource):
    """WindowSource port over a local file; opens overviews lazily, read-only."""

    def __init__(self, src: Any, path: str) -> None:
        super().__init__(src)
        self._path = path

    def read_preview(self, bands: int, out_height: int, out_width: int) -> tuple[PreviewBand, ...]:
        return ()  # a window read never reads the whole file, not even reduced

    def overview_size(self, index: int) -> tuple[int, int]:
        with rasterio.open(self._path, "r", overview_level=index) as ov:
            return int(ov.width), int(ov.height)

    def read_window(
        self,
        overview_level: int | None,
        bands: int,
        col_off: int,
        row_off: int,
        width: int,
        height: int,
    ) -> tuple[PreviewBand, ...]:
        kwargs: dict[str, Any] = (
            {} if overview_level is None else {"overview_level": overview_level}
        )
        with rasterio.open(self._path, "r", **kwargs) as ds:
            arr = ds.read(
                list(range(1, bands + 1)),
                window=Window(col_off, row_off, width, height),
                boundless=False,
            )
        if str(arr.dtype) != self.dtype or arr.shape != (bands, height, width):
            raise InvalidGeoTiffError("invalid GeoTIFF")
        return tuple(tuple(tuple(float(v) for v in row) for row in band) for band in arr)


def read_window(
    path: str | os.PathLike[str],
    col_off: int,
    row_off: int,
    width: int,
    height: int,
    *,
    overview_level: int | None = None,
    bands: int = 1,
) -> WindowReadResult:
    """Read one window; raises only GeoTiffReadError / WindowReadError subclasses."""
    check_window_arguments(col_off, row_off, width, height, bands)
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
            return read_window_from_source(
                RasterioWindowSource(src, real),
                col_off,
                row_off,
                width,
                height,
                overview_level=overview_level,
                bands=bands,
            )
    except (GeoTiffReadError, WindowReadError):
        raise
    except Exception as exc:  # rasterio/GDAL/numpy errors never leak
        raise InvalidGeoTiffError("invalid GeoTIFF") from exc
