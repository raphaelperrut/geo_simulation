"""GEO-0505 adapter: rasterio composite GeoTIFF writer (atomic, base immutable, handle re-read).

- The base is opened only with mode "r"; it is never a write target.
- The output goes to an unpredictable temp file (mkstemp, mode 0600) in the SAME directory as the
  destination, is validated through an open O_NOFOLLOW handle and only then renamed over the
  destination (os.replace, atomic on one volume). The temp file is always removed in ``finally``.
- After the rename the destination is checked against the validated handle by st_dev+st_ino, so
  nothing can swap the file between validation and publication (no path-based TOCTOU).
- GDAL/rasterio errors map to stable domain codes; no path or GDAL message is raised/logged.
- Two writers on the same destination are last-write-wins; callers must not share a destination.
"""

import contextlib
import logging
import os
import tempfile
from typing import Any

import numpy as np
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.transform import Affine  # type: ignore[import-untyped]
from rasterio.windows import Window  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0502_leitura_de_cog_por_janela import RasterioWindowSource
from contexts.raster.application.geo_0501_leitura_de_geotiff import PreviewBand, safe_path
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import PatchResult
from contexts.raster.application.geo_0505_escrita_de_geotiff_composto import (
    CompositeError,
    CompositeReadback,
    CompositeResult,
    CompositeSpec,
    CompositeWriteError,
    RereadMismatchError,
    check_readback,
    compose_geotiff,
)
from contexts.raster.domain.geospatial_reference import (
    GeoTiffReadError,
    InvalidGeoTiffError,
    PatchSpec,
)

_LOG = logging.getLogger(__name__)
BLOCK_SIZE = 256  # tile edge of the output (multiple of 16, GDAL requirement)
_ENV = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "GDAL_HTTP_UNSAFESSL": "NO",
    "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".none",
    "GDAL_PAM_ENABLED": "NO",
}


def _canonical_equal(a: str | None, b: str | None) -> bool:
    """CRS equality on the canonical parsed form, not on the raw strings."""
    if not a or not b:
        return False
    try:
        return bool(CRS.from_user_input(a) == CRS.from_user_input(b))
    except Exception:
        return False


def _fill(
    base: Any, dst: Any, spec: CompositeSpec, window: PatchSpec, data: tuple[PreviewBand, ...]
) -> None:
    patch = np.asarray(data, dtype=spec.dtype)  # (bands, rows, cols)
    for row in range(0, spec.height, BLOCK_SIZE):
        for col in range(0, spec.width, BLOCK_SIZE):
            win = Window(
                col, row, min(BLOCK_SIZE, spec.width - col), min(BLOCK_SIZE, spec.height - row)
            )
            block = base.read(window=win)
            c0, r0 = max(col, window.col_off), max(row, window.row_off)
            c1 = min(col + int(win.width), window.col_off + window.width)
            r1 = min(row + int(win.height), window.row_off + window.height)
            if c1 > c0 and r1 > r0:
                bands = patch.shape[0]
                block[:bands, r0 - row : r1 - row, c0 - col : c1 - col] = patch[
                    :, r0 - window.row_off : r1 - window.row_off,
                    c0 - window.col_off : c1 - window.col_off,
                ]  # fmt: skip
            dst.write(block, window=win)


def _readback(fd: int) -> CompositeReadback:
    """Read the profile of the output through the already opened handle."""
    with rasterio.open(f"/dev/fd/{fd}", "r") as out:
        t = out.transform
        return CompositeReadback(
            crs=out.crs.to_string() if out.crs is not None else None,
            transform=(t.a, t.b, t.c, t.d, t.e, t.f),
            width=int(out.width),
            height=int(out.height),
            dtype=str(out.dtypes[0]),
            band_count=int(out.count),
            nodata=out.nodata,
            crs_equal=False,  # filled by the caller (needs the spec CRS)
        )


class RasterioCompositeWriter:
    """CompositeWriter port implementation."""

    def write_composite(
        self,
        base: str,
        destination: str,
        spec: CompositeSpec,
        window: PatchSpec,
        data: tuple[PreviewBand, ...],
    ) -> CompositeReadback:
        tmp = ""
        fd = -1
        try:
            tmp_fd, tmp = tempfile.mkstemp(
                prefix=".geo-composite-", suffix=".tmp", dir=os.path.dirname(destination)
            )
            os.fchmod(tmp_fd, 0o600)
            os.close(tmp_fd)
            profile = {
                "driver": "GTiff",
                "width": spec.width,
                "height": spec.height,
                "count": spec.band_count,
                "dtype": spec.dtype,
                "crs": CRS.from_user_input(spec.crs),
                "transform": Affine(*spec.transform),
                "nodata": spec.nodata,
                "tiled": True,
                "blockxsize": BLOCK_SIZE,
                "blockysize": BLOCK_SIZE,
            }
            with (
                rasterio.Env(**_ENV),
                rasterio.open(base, "r") as src,
                rasterio.open(tmp, "w", **profile) as dst,
            ):
                _fill(src, dst, spec, window, data)
            fd = os.open(tmp, os.O_RDONLY | os.O_NOFOLLOW)
            with rasterio.Env(**_ENV):
                back = _readback(fd)
            back = CompositeReadback(
                **{**back.__dict__, "crs_equal": _canonical_equal(spec.crs, back.crs)}
            )
            check_readback(spec, back)  # validated BEFORE publishing
            validated = os.fstat(fd)
            os.replace(tmp, destination)
            tmp = ""
            published = os.stat(destination, follow_symlinks=False)
            if (published.st_dev, published.st_ino) != (validated.st_dev, validated.st_ino):
                raise RereadMismatchError("output does not match the base profile")
            return back
        except CompositeError:
            raise
        except Exception:
            _LOG.warning("composite write failed code=%s", CompositeWriteError.code)
            raise CompositeWriteError("composite write failed") from None
        finally:
            if fd >= 0:
                with contextlib.suppress(OSError):
                    os.close(fd)
            if tmp:
                with contextlib.suppress(OSError):
                    os.unlink(tmp)


def write_composite_geotiff(
    base_path: str | os.PathLike[str],
    destination: str | os.PathLike[str],
    patch: PatchResult,
    *,
    writer: RasterioCompositeWriter | None = None,
) -> CompositeResult:
    """Write ``patch`` over the base into ``destination``; raises only domain errors."""
    real = safe_path(base_path)
    try:
        env = rasterio.Env(**_ENV)
        src_cm = rasterio.open(real, "r")
    except Exception:
        raise InvalidGeoTiffError("invalid GeoTIFF") from None
    try:
        with env, src_cm as src:
            return compose_geotiff(
                RasterioWindowSource(src, real),
                real,
                destination,
                patch,
                writer or RasterioCompositeWriter(),
            )
    except (CompositeError, GeoTiffReadError):
        raise
    except Exception:
        raise CompositeWriteError("composite write failed") from None
