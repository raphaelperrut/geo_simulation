"""Write and verify a local, single-band mask GeoTIFF."""

import hashlib

import numpy as np
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.transform import Affine  # type: ignore[import-untyped]

from contexts.editing.adapters.geo_0704_temp_session import MaskExportSession
from contexts.editing.application.geo_0704_export_de_mascara import ExportedMask
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask, PatchGrid
from contexts.editing.domain.geo_0704_export_errors import ExportWriteError

# Both 0 (unselected) and 1 (selected) are valid mask pixels.
_NODATA = 255
_ENV = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "GDAL_PAM_ENABLED": "NO",
    "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".none",
    "PROJ_NETWORK": "OFF",
}


class RasterioMaskGeoTiffWriter:
    def __init__(self, session: MaskExportSession) -> None:
        self._session = session

    def write_geotiff(self, mask: Mask, grid: PatchGrid) -> ExportedMask:
        with self._session._new_file(".tif") as (path, stream), rasterio.Env(**_ENV):
            crs = CRS.from_string(grid.crs)
            transform = Affine(*grid.transform)
            pixels = np.frombuffer(mask.data, dtype=np.uint8).reshape(mask.height, mask.width)
            # The file object keeps GDAL bound to the exclusive handle, via a memory file.
            with rasterio.open(
                stream,
                "w",
                driver="GTiff",
                width=mask.width,
                height=mask.height,
                count=1,
                dtype="uint8",
                crs=crs,
                transform=transform,
                nodata=_NODATA,
            ) as output:
                output.write(pixels, 1)
            size = stream.tell()
            stream.seek(0)
            with rasterio.open(stream, "r", driver="GTiff") as output:
                if (
                    (output.width, output.height) != (mask.width, mask.height)
                    or output.crs != crs
                    or output.transform != transform
                    or output.dtypes != ("uint8",)
                    or output.nodata != _NODATA
                ):
                    raise ExportWriteError("mask GeoTIFF readback did not match its patch profile")
            stream.seek(0)
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        return ExportedMask(
            path, "geotiff", mask.width, mask.height, size, digest, grid.crs, grid.transform
        )
