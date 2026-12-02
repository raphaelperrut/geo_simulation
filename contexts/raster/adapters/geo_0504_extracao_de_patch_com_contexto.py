"""GEO-0504 adapter: rasterio source + temporary PNG writer (stdlib zlib/struct).

The PNG goes to an exclusive temp file (mkstemp, O_EXCL, mode 0600) in the system temp dir, with
an unpredictable name unrelated to ROI/CRS/time. It is always unlinked on context exit; a failed
removal is logged as a warning (path only in the internal log) and never raised.
"""

import logging
import math
import os
import struct
import tempfile
import zlib
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager

import rasterio  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0502_leitura_de_cog_por_janela import RasterioWindowSource
from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    Bounds,
    PreviewBand,
    safe_path,
)
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import CrsTransformFactory
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import (
    PatchError,
    PatchResult,
    PixelRoi,
    TempFileError,
    extract_patch_from_source,
)
from contexts.raster.domain.geospatial_reference import (
    CoordinateConversionError,
    GeoTiffReadError,
    InvalidGeoTiffError,
    WindowReadError,
)

_LOG = logging.getLogger(__name__)
_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_COLOR_TYPE = {1: 0, 3: 2}  # grayscale, RGB


def _chunk(kind: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc)


def _scale(data: tuple[PreviewBand, ...], dtype: str, nodata: float | None) -> list[list[int]]:
    """8-bit samples per band; uint8 verbatim, others min-max over valid samples."""

    def valid(v: float) -> bool:
        return math.isfinite(v) and (nodata is None or math.isnan(nodata) or v != nodata)

    values = [v for band in data for row in band for v in row if valid(v)]
    lo, hi = (min(values), max(values)) if values else (0.0, 0.0)
    out: list[list[int]] = []
    for band in data:
        flat: list[int] = []
        for row in band:
            for v in row:
                if not valid(v):
                    flat.append(0)
                elif dtype == "uint8":
                    flat.append(int(v))
                else:
                    flat.append(0 if hi == lo else round((v - lo) * 255.0 / (hi - lo)))
        out.append(flat)
    return out


def encode_png(data: tuple[PreviewBand, ...], dtype: str, nodata: float | None) -> bytes:
    bands = len(data)
    if bands not in _COLOR_TYPE or not data[0] or not data[0][0]:
        raise PatchError("unsupported band count for PNG")
    height, width = len(data[0]), len(data[0][0])
    planes = _scale(data, dtype, nodata)
    raw = bytearray()
    for r in range(height):
        raw.append(0)  # filter: none
        for c in range(width):
            raw.extend(planes[b][r * width + c] for b in range(bands))
    header = struct.pack(">IIBBBBB", width, height, 8, _COLOR_TYPE[bands], 0, 0, 0)
    return (
        _SIGNATURE
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + _chunk(b"IEND", b"")
    )


class TempPngWriter:
    """PngWriter port implementation."""

    def write(
        self, data: tuple[PreviewBand, ...], dtype: str, nodata: float | None
    ) -> AbstractContextManager[str]:
        return self._write(data, dtype, nodata)

    @contextmanager
    def _write(
        self, data: tuple[PreviewBand, ...], dtype: str, nodata: float | None
    ) -> Iterator[str]:
        payload = encode_png(data, dtype, nodata)
        try:
            fd, name = tempfile.mkstemp(prefix="geo-patch-", suffix=".png")
        except OSError:
            raise TempFileError("temporary file could not be created") from None
        try:
            try:
                os.fchmod(fd, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(payload)
            except OSError:
                raise TempFileError("temporary file could not be written") from None
            yield name
        finally:
            try:
                os.unlink(name)
            except FileNotFoundError:
                pass
            except OSError:
                _LOG.warning("temporary patch file could not be removed: %s", name)


def extract_patch(
    path: str | os.PathLike[str],
    *,
    pixels: PixelRoi | None = None,
    bounds: Bounds | None = None,
    roi_crs: str | None = None,
    crs_factory: CrsTransformFactory | None = None,
    margin: int = 0,
    bands: int = 1,
    writer: TempPngWriter | None = None,
) -> AbstractContextManager[PatchResult]:
    """Open a local GeoTIFF/COG read-only and extract a patch (context manager)."""
    return _extract_path(path, pixels, bounds, roi_crs, crs_factory, margin, bands, writer)


@contextmanager
def _extract_path(
    path: str | os.PathLike[str],
    pixels: PixelRoi | None,
    bounds: Bounds | None,
    roi_crs: str | None,
    crs_factory: CrsTransformFactory | None,
    margin: int,
    bands: int,
    writer: TempPngWriter | None,
) -> Iterator[PatchResult]:
    real = safe_path(path)
    yielded = False
    try:
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_UNSAFESSL="NO",
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".none",
                GDAL_PAM_ENABLED="NO",
            ),
            rasterio.open(real, "r") as src,
            extract_patch_from_source(
                RasterioWindowSource(src, real),
                writer or TempPngWriter(),
                pixels=pixels,
                bounds=bounds,
                roi_crs=roi_crs,
                crs_factory=crs_factory,
                margin=margin,
                bands=bands,
            ) as result,
        ):
            yielded = True
            yield result
    except (PatchError, GeoTiffReadError, WindowReadError, CoordinateConversionError):
        raise
    except Exception as exc:
        if yielded:
            raise  # the caller block errors are not translated
        raise InvalidGeoTiffError("invalid GeoTIFF") from exc
