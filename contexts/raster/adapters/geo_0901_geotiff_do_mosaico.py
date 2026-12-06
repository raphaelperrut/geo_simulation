"""Write an RGB mosaic as an internal Web Mercator GeoTIFF."""

import hashlib
import os
import tempfile
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import numpy as np
from rasterio.io import MemoryFile  # type: ignore[import-untyped]
from rasterio.transform import from_bounds  # type: ignore[import-untyped]

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TILE_CRS
from contexts.raster.application.geo_0901_mosaico_do_cache import MOSAIC_BANDS, Mosaic
from contexts.raster.domain.geospatial_reference import MosaicWriteError


@dataclass(frozen=True)
class GeoTiffResult:
    sha256: str
    size_bytes: int


def _copy_geotiff(encoded: BinaryIO, target: BinaryIO) -> GeoTiffResult:
    digest = hashlib.sha256()
    size = 0
    while chunk := encoded.read(1024 * 1024):
        if target.write(chunk) != len(chunk):
            raise OSError("incomplete GeoTIFF write")
        digest.update(chunk)
        size += len(chunk)
    target.flush()
    return GeoTiffResult(digest.hexdigest(), size)


def _publish(encoded: BinaryIO, path: Path) -> GeoTiffResult:
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".mosaic-")
    try:
        with os.fdopen(fd, "wb") as temporary:
            result = _copy_geotiff(encoded, temporary)
            os.fsync(temporary.fileno())
        os.replace(name, path)
    except BaseException:
        with suppress(FileNotFoundError):
            os.unlink(name)
        raise
    return result


def write_mosaic_geotiff(
    mosaic: Mosaic, destination: str | os.PathLike[str] | BinaryIO
) -> GeoTiffResult:
    """Publish atomically to a path, or copy to an empty, seekable caller-owned stream."""
    try:
        if mosaic.bands != MOSAIC_BANDS or min(mosaic.width, mosaic.height) < 1:
            raise ValueError("invalid RGB mosaic dimensions")
        pixels = np.frombuffer(mosaic.pixels, dtype=np.uint8).reshape(
            mosaic.height, mosaic.width, MOSAIC_BANDS
        )
        with MemoryFile() as encoded:
            with encoded.open(
                driver="GTiff",
                width=mosaic.width,
                height=mosaic.height,
                count=mosaic.bands,
                dtype="uint8",
                crs=TILE_CRS,
                transform=from_bounds(*mosaic.bounds_3857, mosaic.width, mosaic.height),
                compress="deflate",
                photometric="RGB",
            ) as writer:
                writer.write(pixels.transpose(2, 0, 1))
            if isinstance(destination, (str, os.PathLike)):
                return _publish(encoded, Path(destination))
            if destination.seek(0, os.SEEK_END) != 0:
                raise ValueError("GeoTIFF output stream must be empty")
            try:
                return _copy_geotiff(encoded, destination)
            except Exception:
                destination.seek(0)
                destination.truncate()
                raise
    except Exception:
        raise MosaicWriteError("mosaic GeoTIFF could not be written") from None
