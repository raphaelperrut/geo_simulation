"""GEO-0501 / AC-GEO-0501-FR-01: GeoTIFF reading with controlled synthetic fixtures."""

from pathlib import Path

import numpy as np
import pytest
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.transform import Affine, from_origin  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0501_leitura_de_geotiff import read_geotiff
from contexts.raster.application.geo_0501_leitura_de_geotiff import (
    MAX_PREVIEW_BANDS,
    MAX_PREVIEW_DIMENSION,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidGeoTiffError,
    MissingCrsError,
    MissingGeoreferenceError,
)

pytestmark = pytest.mark.geo
SEED = 501


def _write(
    path: Path,
    *,
    width: int = 8,
    height: int = 6,
    count: int = 1,
    dtype: str = "uint8",
    crs: str | None = "EPSG:32723",
    transform: Affine | None = None,
    nodata: float | None = None,
) -> Path:
    rng = np.random.default_rng(SEED)
    data = rng.integers(1, 200, size=(count, height, width)).astype(dtype)
    kwargs: dict[str, object] = {}
    if crs is not None:
        kwargs["crs"] = CRS.from_string(crs)
    if transform is not None:
        kwargs["transform"] = transform
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=width,
        height=height,
        count=count,
        dtype=dtype,
        nodata=nodata,
        **kwargs,
    ) as dst:
        dst.write(data)
    return path


def test_positive_metadata(tmp_path: Path) -> None:
    tf = from_origin(500000.0, 7000000.0, 10.0, 10.0)
    p = _write(tmp_path / "a.tif", count=3, nodata=0, transform=tf)
    r = read_geotiff(p)
    assert r.dataset.grid.crs == "EPSG:32723"
    assert (r.dataset.grid.width, r.dataset.grid.height) == (8, 6)
    assert r.dataset.grid.transform == (10.0, 0.0, 500000.0, 0.0, -10.0, 7000000.0)
    assert r.dataset.grid.rotated is False
    assert r.transform.apply(0, 0) == (500000.0, 7000000.0)
    assert r.bounds == (500000.0, 6999940.0, 500080.0, 7000000.0)
    assert r.nodata == 0.0
    assert r.dataset.nodata_policy == "PER_BAND"
    assert r.band_count == 3
    assert r.dtype == "uint8"
    assert len(r.preview) == 3
    assert (len(r.preview[0]), len(r.preview[0][0])) == (6, 8)


def test_float_dtype_nan_nodata_and_no_nodata(tmp_path: Path) -> None:
    tf = from_origin(-47.0, -23.0, 0.001, 0.001)
    p = _write(
        tmp_path / "f.tif",
        dtype="float32",
        crs="EPSG:4326",
        nodata=float("nan"),
        transform=tf,
    )
    r = read_geotiff(p)
    assert r.dtype == "float32" and r.nodata != r.nodata
    q = _write(tmp_path / "n.tif", crs="EPSG:4326", transform=tf)
    rn = read_geotiff(q)
    assert rn.nodata is None and rn.dataset.nodata_policy == "NONE"


def test_rotated_grid_declared(tmp_path: Path) -> None:
    tf = Affine(10.0, 2.0, 500000.0, 1.0, -10.0, 7000000.0)
    r = read_geotiff(_write(tmp_path / "r.tif", transform=tf))
    assert r.dataset.grid.rotated is True


def test_limit_preview_is_reduced_and_band_capped(tmp_path: Path) -> None:
    tf = from_origin(0.0, 1000.0, 1.0, 1.0)
    p = _write(tmp_path / "big.tif", width=600, height=300, count=5, transform=tf)
    r = read_geotiff(p)
    assert r.band_count == 5
    assert len(r.preview) == MAX_PREVIEW_BANDS
    assert len(r.preview[0][0]) == MAX_PREVIEW_DIMENSION
    assert len(r.preview[0]) == MAX_PREVIEW_DIMENSION // 2


def test_limit_single_pixel(tmp_path: Path) -> None:
    tf = from_origin(10.0, 20.0, 5.0, 5.0)
    r = read_geotiff(_write(tmp_path / "one.tif", width=1, height=1, transform=tf))
    assert r.bounds == (10.0, 15.0, 15.0, 20.0)
    assert r.preview[0] == ((r.preview[0][0][0],),)


def test_negative_invalid_file(tmp_path: Path) -> None:
    bad = tmp_path / "bad.tif"
    bad.write_bytes(b"not a tiff")
    with pytest.raises(InvalidGeoTiffError) as exc:
        read_geotiff(bad)
    assert str(tmp_path) not in str(exc.value)
    with pytest.raises(InvalidGeoTiffError):
        read_geotiff(tmp_path / "missing.tif")
    with pytest.raises(InvalidGeoTiffError):
        read_geotiff(tmp_path)


def test_negative_symlink_rejected(tmp_path: Path) -> None:
    tf = from_origin(0.0, 10.0, 1.0, 1.0)
    real = _write(tmp_path / "real.tif", transform=tf)
    link = tmp_path / "link.tif"
    link.symlink_to(real)
    with pytest.raises(InvalidGeoTiffError):
        read_geotiff(link)


def test_negative_non_gtiff_driver(tmp_path: Path) -> None:
    p = tmp_path / "x.png"
    with rasterio.open(p, "w", driver="PNG", width=4, height=4, count=1, dtype="uint8") as dst:
        dst.write(np.ones((1, 4, 4), dtype="uint8"))
    with pytest.raises(InvalidGeoTiffError):
        read_geotiff(p)


def test_negative_missing_crs(tmp_path: Path) -> None:
    tf = from_origin(0.0, 10.0, 1.0, 1.0)
    with pytest.raises(MissingCrsError):
        read_geotiff(_write(tmp_path / "nocrs.tif", crs=None, transform=tf))


def test_negative_missing_georeference(tmp_path: Path) -> None:
    with pytest.raises(MissingGeoreferenceError):
        read_geotiff(_write(tmp_path / "nogeo.tif"))
