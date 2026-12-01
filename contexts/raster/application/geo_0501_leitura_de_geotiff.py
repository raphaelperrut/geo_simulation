"""GEO-0501: GeoTIFF reading (CRS, transform, bounds, nodata, bands, dtype, preview).

Application layer: orchestrates validation and conversion of a GeoTiffSource port to domain types.
The rasterio I/O itself lives in contexts/raster/adapters/geo_0501_leitura_de_geotiff.py
(architecture rule DEP003), which implements the GeoTiffSource port defined here.
No rasterio/GDAL exception, path or stack leaks to the caller.
"""

import math
import os
import stat
from dataclasses import dataclass
from typing import Protocol

from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidGeoTiffError,
    MissingCrsError,
    MissingGeoreferenceError,
    RasterDataset,
    TilePyramid,
)
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform

MAX_DIMENSION = 100_000
MAX_BANDS = 64
MAX_PREVIEW_DIMENSION = 256
MAX_PREVIEW_BANDS = 3

Bounds = tuple[float, float, float, float]
PreviewBand = tuple[tuple[float, ...], ...]


@dataclass(frozen=True)
class GeoTiffReadResult:
    dataset: RasterDataset
    transform: AffineTransform
    bounds: Bounds  # (left, bottom, right, top)
    nodata: float | None
    band_count: int
    dtype: str
    preview: tuple[PreviewBand, ...]


class GeoTiffSource(Protocol):
    """Port: read-only view of an opened GeoTIFF (implemented by the adapter)."""

    driver: str
    width: int
    height: int
    count: int
    dtype: str
    crs: str | None
    transform: tuple[float, float, float, float, float, float]
    nodata: float | None
    overview_factors: tuple[int, ...]

    def read_preview(
        self, bands: int, out_height: int, out_width: int
    ) -> tuple[PreviewBand, ...]: ...


_INT_RANGES: dict[str, tuple[int, int]] = {
    "uint8": (0, 2**8 - 1),
    "uint16": (0, 2**16 - 1),
    "uint32": (0, 2**32 - 1),
    "int8": (-(2**7), 2**7 - 1),
    "int16": (-(2**15), 2**15 - 1),
    "int32": (-(2**31), 2**31 - 1),
}
_FLOAT_MAX: dict[str, float] = {"float32": 3.4028234663852886e38, "float64": 1.7976931348623157e308}


def safe_path(path: str | os.PathLike[str]) -> str:
    try:
        raw = os.fspath(path)
        if "\x00" in raw:
            raise InvalidGeoTiffError("invalid GeoTIFF")
        if os.path.islink(raw):
            raise InvalidGeoTiffError("invalid GeoTIFF")
        real = os.path.realpath(raw, strict=True)
        if not stat.S_ISREG(os.stat(real).st_mode):
            raise InvalidGeoTiffError("invalid GeoTIFF")
    except (OSError, TypeError, ValueError) as exc:
        raise InvalidGeoTiffError("invalid GeoTIFF") from exc
    return real


def _nodata_for_dtype(nodata: float | None, dtype: str) -> float | None:
    if nodata is None:
        return None
    value = float(nodata)
    if dtype not in _INT_RANGES and dtype not in _FLOAT_MAX:
        raise InvalidGeoTiffError("invalid GeoTIFF")
    if math.isnan(value):
        if dtype not in _FLOAT_MAX:
            raise InvalidGeoTiffError("invalid GeoTIFF")
        return value
    if dtype in _INT_RANGES:
        low, high = _INT_RANGES[dtype]
        if math.isinf(value) or value != int(value) or not low <= value <= high:
            raise InvalidGeoTiffError("invalid GeoTIFF")
    elif not math.isinf(value) and abs(value) > _FLOAT_MAX[dtype]:
        raise InvalidGeoTiffError("invalid GeoTIFF")
    return value


def extract_geotiff(src: GeoTiffSource) -> GeoTiffReadResult:
    if src.driver != "GTiff":
        raise InvalidGeoTiffError("invalid GeoTIFF")
    width, height, count = src.width, src.height, src.count
    if not (1 <= width <= MAX_DIMENSION and 1 <= height <= MAX_DIMENSION):
        raise InvalidGeoTiffError("invalid GeoTIFF")
    if not 1 <= count <= MAX_BANDS:
        raise InvalidGeoTiffError("invalid GeoTIFF")
    dtype = src.dtype
    if dtype not in _INT_RANGES and dtype not in _FLOAT_MAX:
        raise InvalidGeoTiffError("invalid GeoTIFF")

    if not src.crs:
        raise MissingCrsError("raster has no CRS")
    crs = src.crs

    coeffs = src.transform
    identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    if not all(math.isfinite(v) for v in coeffs) or tuple(coeffs) == identity:
        raise MissingGeoreferenceError("raster has no usable georeference")
    try:
        affine = AffineTransform.from_sequence(coeffs)
    except ValueError as exc:
        raise MissingGeoreferenceError("raster has no usable georeference") from exc

    corners = [affine.apply(c, r) for c, r in ((0, 0), (width, 0), (0, height), (width, height))]
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    bounds: Bounds = (min(xs), min(ys), max(xs), max(ys))
    if not all(math.isfinite(v) for v in bounds):
        raise MissingGeoreferenceError("raster has no usable georeference")

    nodata = _nodata_for_dtype(src.nodata, dtype)
    rotated = coeffs[1] != 0 or coeffs[3] != 0
    grid = GridSpec(crs=crs, transform=coeffs, width=width, height=height, rotated=rotated)
    levels = tuple(sorted({int(f) for f in src.overview_factors if f >= 2}))
    dataset = RasterDataset(
        grid=grid,
        pyramid=TilePyramid(levels=levels),
        nodata_policy="PER_BAND" if nodata is not None else "NONE",
        alpha_policy="NONE",
        partial_pixel_policy="BINARY",
        antimeridian_strategy="NOT_APPLICABLE",
        polar_strategy="NOT_APPLICABLE",
    )

    scale = min(1.0, MAX_PREVIEW_DIMENSION / max(width, height))
    out_w, out_h = max(1, round(width * scale)), max(1, round(height * scale))
    preview = src.read_preview(min(count, MAX_PREVIEW_BANDS), out_h, out_w)
    return GeoTiffReadResult(dataset, affine, bounds, nodata, count, dtype, preview)
