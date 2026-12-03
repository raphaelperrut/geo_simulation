"""GEO-0505: composite GeoTIFF writing (edited patch over an immutable base).

Application layer: validates that the patch (GEO-0504 PatchResult) fits the base, refuses an
output that is the same file as the base and delegates the pixel I/O to a CompositeWriter port.
rasterio lives in contexts/raster/adapters/geo_0505_escrita_de_geotiff_composto.py (rule DEP003).

Conventions:
- The base is immutable: it is only read; the output is always a different file (same path,
  symlink or hardlink to the base, i.e. same st_dev+st_ino, is refused).
- CRS, transform, resolution, dtype and nodata of the output come from the base (profile) and
  are cross-checked against the PatchMetadata; they are never inferred.
- Tolerances are the named constants below; they apply to the post-write re-read validation and
  to the patch/base compatibility checks.
- Concurrency: two writers on the same destination are last-write-wins (atomic rename); callers
  must not share a destination without their own lock.
- Domain errors carry a stable ``code`` and never a path or a GDAL message.
"""

import math
import os
import stat
from dataclasses import dataclass
from typing import Protocol

from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    _FLOAT_MAX,
    _INT_RANGES,
    MAX_BANDS,
    GeoTiffSource,
    PreviewBand,
    extract_geotiff,
)
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import PatchResult
from contexts.raster.domain.geospatial_reference import GridSpec, PatchSpec
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform

# Relative/absolute tolerance (CRS units) when comparing affine coefficients (origin, pixel size,
# rotation terms). GeoTIFF stores doubles, so a faithful round trip is exact; 1e-9 only absorbs
# float noise and is far below any real pixel size.
TRANSFORM_REL_TOL = 1e-9
TRANSFORM_ABS_TOL = 1e-9
# Relative/absolute tolerance for nodata (covers -0.0 vs 0.0 and float32 representation of the
# value). NaN equals NaN by rule (isnan on both sides); None only equals None.
NODATA_REL_TOL = 1e-6
NODATA_ABS_TOL = 1e-9

Coeffs = tuple[float, float, float, float, float, float]


class CompositeError(Exception):
    """Base domain error of the composite write (stable code, never a path or GDAL text)."""

    code = "COMPOSITE_ERROR"


class SameInputOutputError(CompositeError):
    """The destination is the base itself (same path, symlink or hardlink)."""

    code = "OUTPUT_IS_INPUT"


class InvalidOutputPathError(CompositeError):
    """The destination is empty, has NUL, a symlink in the tree or a missing/invalid parent."""

    code = "INVALID_OUTPUT_PATH"


class IncompatiblePatchError(CompositeError):
    """The patch does not match the base (CRS, dtype, bands, nodata, window, transform, data)."""

    code = "INCOMPATIBLE_PATCH"


class CompositeWriteError(CompositeError):
    """Writing the temporary file or renaming it failed."""

    code = "WRITE_FAILED"


class RereadMismatchError(CompositeError):
    """The re-read output differs from the base profile beyond the named tolerances."""

    code = "REREAD_MISMATCH"


@dataclass(frozen=True)
class CompositeSpec:
    """Output profile, copied from the base (never inferred from the patch pixels)."""

    crs: str
    transform: Coeffs
    width: int
    height: int
    dtype: str
    band_count: int
    nodata: float | None


@dataclass(frozen=True)
class CompositeReadback:
    """What the adapter read back (by open handle) from the written output."""

    crs: str | None
    transform: Coeffs
    width: int
    height: int
    dtype: str
    band_count: int
    nodata: float | None
    crs_equal: bool  # adapter compares the canonical CRS forms (not the raw strings)


@dataclass(frozen=True)
class CompositeResult:
    """Outcome of a composite write; carries no filesystem path."""

    spec: CompositeSpec
    window: PatchSpec
    bands_written: int


class CompositeWriter(Protocol):
    """Port: writes base+patch to ``destination`` atomically and returns the re-read profile.

    ``base`` is only opened read-only. ``destination`` is already validated (see
    resolve_destination). Failures MUST be raised as CompositeError subclasses.
    """

    def write_composite(
        self,
        base: str,
        destination: str,
        spec: CompositeSpec,
        window: PatchSpec,
        data: tuple[PreviewBand, ...],
    ) -> CompositeReadback: ...


def _isclose(a: float, b: float, rel: float, abs_: float) -> bool:
    return math.isclose(a, b, rel_tol=rel, abs_tol=abs_)


def nodata_equal(a: float | None, b: float | None) -> bool:
    """None == None; NaN == NaN; otherwise within NODATA_REL_TOL/NODATA_ABS_TOL (-0 == 0)."""
    if a is None or b is None:
        return a is None and b is None
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return _isclose(a, b, NODATA_REL_TOL, NODATA_ABS_TOL)


def transform_equal(a: Coeffs, b: Coeffs) -> bool:
    """Coefficient-wise comparison within TRANSFORM_REL_TOL/TRANSFORM_ABS_TOL."""
    return len(a) == len(b) == 6 and all(
        _isclose(x, y, TRANSFORM_REL_TOL, TRANSFORM_ABS_TOL) for x, y in zip(a, b, strict=True)
    )


def _identity(path: str) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return None
    return (st.st_dev, st.st_ino)


def resolve_destination(base: str, destination: str | os.PathLike[str]) -> str:
    """Validate a (possibly not yet existing) destination and return its resolved path.

    The parent directory is resolved and must not hide a symlink; an existing destination must be
    a regular file that is not the base (compared by st_dev+st_ino, not by text).
    """
    try:
        raw = os.fspath(destination)
        if not isinstance(raw, str) or not raw or "\x00" in raw:
            raise InvalidOutputPathError("invalid output path")
        absolute = os.path.abspath(raw)
        name = os.path.basename(absolute)
        parent = os.path.dirname(absolute)
        if not name or name in (".", ".."):
            raise InvalidOutputPathError("invalid output path")
        if os.path.realpath(parent, strict=True) != parent or not os.path.isdir(parent):
            raise InvalidOutputPathError("invalid output path")
        target = os.path.join(parent, name)
        if os.path.islink(target):
            raise InvalidOutputPathError("invalid output path")
        base_id = _identity(base)
        if base_id is None:
            raise InvalidOutputPathError("invalid output path")
        if os.path.realpath(target) == os.path.realpath(base):
            raise SameInputOutputError("output must differ from the input")
        existing = _identity(target)
        if existing is not None:
            if not stat.S_ISREG(os.stat(target).st_mode):
                raise InvalidOutputPathError("invalid output path")
            if existing == base_id:
                raise SameInputOutputError("output must differ from the input")
    except CompositeError:
        raise
    except (OSError, TypeError, ValueError):
        raise InvalidOutputPathError("invalid output path") from None
    return target


def _check_patch(grid: GridSpec, spec: CompositeSpec, patch: PatchResult) -> PatchSpec:
    md = patch.metadata
    window = md.window
    if md.crs != spec.crs:
        raise IncompatiblePatchError("patch CRS differs from the base")
    if md.dtype != spec.dtype:
        raise IncompatiblePatchError("patch dtype differs from the base")
    if not 1 <= md.band_count <= min(spec.band_count, MAX_BANDS):
        raise IncompatiblePatchError("patch band count does not fit the base")
    if not nodata_equal(md.nodata, spec.nodata):
        raise IncompatiblePatchError("patch nodata differs from the base")
    if not window.within(grid):
        raise IncompatiblePatchError("patch window outside the base")
    if md.size != (window.width, window.height):
        raise IncompatiblePatchError("patch size does not match its window")
    base_affine = AffineTransform.from_sequence(spec.transform)
    ox, oy = base_affine.apply(window.col_off, window.row_off)
    a, b, _, d, e, _ = spec.transform
    expected: Coeffs = (a, b, ox, d, e, oy)
    local = md.transform
    actual: Coeffs = (local.a, local.b, local.c, local.d, local.e, local.f)
    if not transform_equal(expected, actual):
        raise IncompatiblePatchError("patch transform is not aligned with the base")
    data = patch.data
    if (
        len(data) != md.band_count
        or any(len(band) != window.height for band in data)
        or any(len(row) != window.width for band in data for row in band)
    ):
        raise IncompatiblePatchError("patch data does not match its metadata")
    return window


def check_readback(spec: CompositeSpec, back: CompositeReadback) -> None:
    ok = (
        back.crs_equal
        and transform_equal(spec.transform, back.transform)
        and nodata_equal(spec.nodata, back.nodata)
        and (back.width, back.height, back.dtype, back.band_count)
        == (spec.width, spec.height, spec.dtype, spec.band_count)
    )
    if not ok:
        raise RereadMismatchError("output does not match the base profile")


def validate_patch_values(
    data: tuple[PreviewBand, ...], dtype: str, nodata: float | None = None
) -> None:
    """Check the dtype's finite range, allowing NaN only as floating-point nodata."""
    allow_nan = False
    low: float
    high: float
    if dtype in _INT_RANGES:
        low, high = _INT_RANGES[dtype]
    elif dtype in _FLOAT_MAX:
        low, high = -_FLOAT_MAX[dtype], _FLOAT_MAX[dtype]
        allow_nan = nodata is not None and math.isnan(nodata)
    else:
        raise IncompatiblePatchError("unsupported patch dtype")
    if any(
        not (low <= value <= high or (allow_nan and math.isnan(value)))
        for band in data
        for row in band
        for value in row
    ):
        raise IncompatiblePatchError("patch samples must be finite and fit the dtype")


def compose_geotiff(
    src: GeoTiffSource,
    base_path: str,
    destination: str | os.PathLike[str],
    patch: PatchResult,
    writer: CompositeWriter,
) -> CompositeResult:
    """Compose ``patch`` over the base ``src`` into ``destination`` (a different file)."""
    target = resolve_destination(base_path, destination)  # pre-I/O, before anything is written
    meta = extract_geotiff(src)
    grid = meta.dataset.grid
    spec = CompositeSpec(
        crs=grid.crs,
        transform=grid.transform,
        width=grid.width,
        height=grid.height,
        dtype=meta.dtype,
        band_count=meta.band_count,
        nodata=meta.nodata,
    )
    window = _check_patch(grid, spec, patch)
    validate_patch_values(patch.data, spec.dtype, spec.nodata)
    back = writer.write_composite(base_path, target, spec, window, patch.data)
    check_readback(spec, back)
    return CompositeResult(spec=spec, window=window, bands_written=patch.metadata.band_count)


__all__ = [
    "NODATA_ABS_TOL",
    "NODATA_REL_TOL",
    "TRANSFORM_ABS_TOL",
    "TRANSFORM_REL_TOL",
    "CompositeError",
    "CompositeReadback",
    "CompositeResult",
    "CompositeSpec",
    "CompositeWriteError",
    "CompositeWriter",
    "IncompatiblePatchError",
    "InvalidOutputPathError",
    "RereadMismatchError",
    "SameInputOutputError",
    "check_readback",
    "compose_geotiff",
    "nodata_equal",
    "resolve_destination",
    "transform_equal",
]
