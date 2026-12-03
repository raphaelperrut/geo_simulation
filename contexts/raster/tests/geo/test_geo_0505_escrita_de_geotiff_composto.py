"""GEO-0505 / AC-GEO-0505-FR-01: composite GeoTIFF write preserving CRS, transform, nodata.

The COG is generated in the test (seeded, no network, no native GDAL CLI).
"""

import ast
import dataclasses
import json
import os
from pathlib import Path

import numpy as np
import pytest
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.transform import from_origin  # type: ignore[import-untyped]

from contexts.raster.adapters import geo_0505_escrita_de_geotiff_composto as adapter
from contexts.raster.adapters.geo_0504_extracao_de_patch_com_contexto import extract_patch
from contexts.raster.adapters.geo_0505_escrita_de_geotiff_composto import (
    RasterioCompositeWriter,
    write_composite_geotiff,
)
from contexts.raster.application import geo_0505_escrita_de_geotiff_composto as app_module
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import PatchResult
from contexts.raster.application.geo_0505_escrita_de_geotiff_composto import (
    NODATA_ABS_TOL,
    TRANSFORM_ABS_TOL,
    CompositeReadback,
    CompositeSpec,
    CompositeWriteError,
    IncompatiblePatchError,
    InvalidOutputPathError,
    RereadMismatchError,
    SameInputOutputError,
    check_readback,
    nodata_equal,
    transform_equal,
)
from contexts.raster.domain.geospatial_reference import InvalidGeoTiffError

pytestmark = pytest.mark.geo
SEED = 505
W, H = 300, 280
TF = from_origin(500000.0, 7000000.0, 10.0, 10.0)
MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0505/manifest.json"


@pytest.fixture
def base(tmp_path: Path) -> Path:
    data = np.random.default_rng(SEED).integers(1, 60000, size=(3, H, W)).astype("uint16")
    p = tmp_path / "base.tif"
    with rasterio.open(
        p, "w", driver="GTiff", width=W, height=H, count=3, dtype="uint16", nodata=0,
        tiled=True, blockxsize=64, blockysize=64, transform=TF, crs=CRS.from_string("EPSG:32723"),
    ) as dst:  # fmt: skip
        dst.write(data)
    return p


def _const(value: float, size: int) -> tuple[tuple[tuple[float, ...], ...], ...]:
    return (tuple((value,) * size for _ in range(size)),)


def _sha(p: Path) -> bytes:
    return p.read_bytes()


def _edited(base: Path, pixels: tuple[int, int, int, int], margin: int = 0) -> PatchResult:
    with extract_patch(base, pixels=pixels, margin=margin, bands=3) as p:
        edited = tuple(
            tuple(tuple(7.0 for _ in row) for row in band) for band in p.data
        )  # fmt: skip
        return dataclasses.replace(p, data=edited)


def test_manifest_is_synthetic() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert m["issue_id"] == "GEO-0505" and m["files_on_disk"] == [] and m["network"] is False
    assert m["seed"] == SEED
    assert m["tolerances"]["TRANSFORM_ABS_TOL"] == TRANSFORM_ABS_TOL
    assert m["tolerances"]["NODATA_ABS_TOL"] == NODATA_ABS_TOL


def test_composite_preserves_profile_and_overlays_patch(base: Path, tmp_path: Path) -> None:
    patch = _edited(base, (100, 80, 20, 10), margin=5)
    out = tmp_path / "out.tif"
    before = _sha(base)
    result = write_composite_geotiff(base, out, patch)
    assert _sha(base) == before  # base immutable
    assert result.window.col_off == 95 and result.bands_written == 3
    with rasterio.open(base) as b, rasterio.open(out) as o:
        assert o.crs == b.crs and o.transform == b.transform and o.nodata == b.nodata
        assert o.res == b.res == (10.0, 10.0)
        assert (o.width, o.height, o.count, o.dtypes) == (b.width, b.height, b.count, b.dtypes)
        got, ref = o.read(), b.read()
    expected = ref.copy()
    expected[:, 75:95, 95:125] = 7
    assert np.array_equal(got, expected)


def test_patch_crossing_tile_edges(base: Path, tmp_path: Path) -> None:
    patch = _edited(base, (250, 250, 20, 20))  # crosses the 256 tile boundary
    out = tmp_path / "out.tif"
    write_composite_geotiff(base, out, patch)
    with rasterio.open(out) as o:
        got = o.read()
    assert (got[:, 250:270, 250:270] == 7).all() and (got[:, 249, 249] != 7).all()


def test_limit_patch_covers_whole_raster_and_single_pixel(base: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.tif"
    write_composite_geotiff(base, out, _edited(base, (0, 0, 1, 1)))
    with rasterio.open(out) as o:
        assert o.read()[0, 0, 0] == 7
    write_composite_geotiff(base, out, _edited(base, (W - 1, H - 1, 1, 1)))  # replaces output
    with rasterio.open(out) as o:
        got = o.read()
    assert got[0, H - 1, W - 1] == 7 and got[0, 0, 0] != 7


def test_fewer_patch_bands_keep_other_bands(base: Path, tmp_path: Path) -> None:
    with extract_patch(base, pixels=(10, 10, 4, 4), bands=1) as p:
        patch = dataclasses.replace(p, data=_const(9.0, 4))
    out = tmp_path / "out.tif"
    write_composite_geotiff(base, out, patch)
    with rasterio.open(base) as b, rasterio.open(out) as o:
        assert (o.read(1)[10:14, 10:14] == 9).all()
        assert np.array_equal(o.read(2), b.read(2)) and np.array_equal(o.read(3), b.read(3))


def test_same_path_is_refused(base: Path) -> None:
    before = _sha(base)
    with pytest.raises(SameInputOutputError):
        write_composite_geotiff(base, base, _edited(base, (1, 1, 2, 2)))
    with pytest.raises(SameInputOutputError):  # same file by another textual path
        write_composite_geotiff(base, base.parent / "." / "base.tif", _edited(base, (1, 1, 2, 2)))
    assert _sha(base) == before


def test_hardlink_to_base_is_refused(base: Path, tmp_path: Path) -> None:
    link = tmp_path / "hard.tif"
    os.link(base, link)
    before = _sha(base)
    with pytest.raises(SameInputOutputError):
        write_composite_geotiff(base, link, _edited(base, (1, 1, 2, 2)))
    assert _sha(base) == before and _sha(link) == before


def test_symlink_destination_and_parent_are_refused(base: Path, tmp_path: Path) -> None:
    patch = _edited(base, (1, 1, 2, 2))
    sym = tmp_path / "sym.tif"
    sym.symlink_to(base)
    with pytest.raises(InvalidOutputPathError):
        write_composite_geotiff(base, sym, patch)
    real_dir = tmp_path / "real"
    real_dir.mkdir()
    (tmp_path / "linkdir").symlink_to(real_dir)
    with pytest.raises(InvalidOutputPathError):
        write_composite_geotiff(base, tmp_path / "linkdir" / "o.tif", patch)


@pytest.mark.parametrize("bad", ["", "a\x00b.tif", "missing_dir/o.tif", ".."])
def test_invalid_output_paths(base: Path, tmp_path: Path, bad: str) -> None:
    dest = bad if bad in ("", "a\x00b.tif") else str(tmp_path / bad)
    with pytest.raises(InvalidOutputPathError):
        write_composite_geotiff(base, dest, _edited(base, (1, 1, 2, 2)))


def test_directory_destination_is_refused(base: Path, tmp_path: Path) -> None:
    d = tmp_path / "adir"
    d.mkdir()
    with pytest.raises(InvalidOutputPathError):
        write_composite_geotiff(base, d, _edited(base, (1, 1, 2, 2)))


def test_atomic_write_leaves_no_temp_and_keeps_old_output_on_failure(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "out.tif"
    write_composite_geotiff(base, out, _edited(base, (1, 1, 2, 2)))
    first = _sha(out)

    def boom(*_a: object, **_k: object) -> None:
        raise OSError("disk full " + str(tmp_path))

    monkeypatch.setattr(adapter, "_fill", boom)
    with pytest.raises(CompositeWriteError) as info:
        write_composite_geotiff(base, out, _edited(base, (5, 5, 2, 2)))
    assert str(tmp_path) not in str(info.value) and "disk full" not in str(info.value)
    assert _sha(out) == first  # old output intact: never half written
    assert sorted(p.name for p in tmp_path.iterdir()) == ["base.tif", "out.tif"]


def test_temp_is_in_destination_dir_private_and_unpredictable(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[tuple[str, int]] = []
    real_replace = os.replace

    def spy(src: str, dst: str) -> None:
        seen.append((src, os.stat(src).st_mode & 0o777))
        real_replace(src, dst)

    monkeypatch.setattr(os, "replace", spy)
    sub = tmp_path / "dest"
    sub.mkdir()
    for n in ("a.tif", "b.tif"):
        write_composite_geotiff(base, sub / n, _edited(base, (1, 1, 2, 2)))
    assert all(Path(s).parent == sub and mode == 0o600 for s, mode in seen)
    assert seen[0][0] != seen[1][0]


def test_reread_validation_tolerances() -> None:
    tf = (10.0, 0.0, 500000.0, 0.0, -10.0, 7000000.0)
    spec = CompositeSpec("EPSG:32723", tf, 4, 4, "float32", 1, float("nan"))

    def back(**kw: object) -> CompositeReadback:
        base = CompositeReadback("EPSG:32723", tf, 4, 4, "float32", 1, float("nan"), True)
        return dataclasses.replace(base, **kw)  # type: ignore[arg-type]

    check_readback(spec, back())
    check_readback(
        spec, back(transform=(10.0, 0.0, 500000.0 + TRANSFORM_ABS_TOL / 2, 0.0, -10.0, 7e6))
    )
    for bad in (
        back(crs_equal=False),
        back(transform=(10.0, 0.0, 500000.001, 0.0, -10.0, 7e6)),
        back(nodata=0.0),
        back(nodata=None),
        back(dtype="float64"),
        back(band_count=2),
        back(width=5),
    ):
        with pytest.raises(RereadMismatchError):
            check_readback(spec, bad)


def test_nodata_and_transform_helpers() -> None:
    assert nodata_equal(None, None) and not nodata_equal(None, 0.0)
    assert nodata_equal(float("nan"), float("nan")) and not nodata_equal(float("nan"), 0.0)
    assert nodata_equal(0.0, -0.0) and nodata_equal(-9999.0, -9999.0000001)
    assert not nodata_equal(-9999.0, -9998.0)
    assert not transform_equal((1.0,) * 6, (1.0,) * 5)  # type: ignore[arg-type]


def test_float_nan_nodata_roundtrip(tmp_path: Path) -> None:
    p = tmp_path / "f.tif"
    with rasterio.open(
        p, "w", driver="GTiff", width=32, height=32, count=1, dtype="float32", nodata=float("nan"),
        transform=TF, crs=CRS.from_string("EPSG:32723"),
    ) as dst:  # fmt: skip
        dst.write(np.ones((1, 32, 32), dtype="float32"))
    with extract_patch(p, pixels=(4, 4, 4, 4)) as q:
        patch = dataclasses.replace(q, data=_const(2.5, 4))
    out = tmp_path / "o.tif"
    write_composite_geotiff(p, out, patch)
    with rasterio.open(out) as o:
        assert np.isnan(o.nodata) and o.read(1)[4, 4] == 2.5


def test_incompatible_patch_is_refused(base: Path, tmp_path: Path) -> None:
    good = _edited(base, (10, 10, 4, 4))
    out = tmp_path / "out.tif"
    md = good.metadata
    shifted = dataclasses.replace(
        md, transform=dataclasses.replace(md.transform, c=md.transform.c + 10.0)
    )
    cases = [
        dataclasses.replace(good, metadata=dataclasses.replace(md, crs="EPSG:4326")),
        dataclasses.replace(good, metadata=dataclasses.replace(md, dtype="uint8")),
        dataclasses.replace(good, metadata=dataclasses.replace(md, nodata=5.0)),
        dataclasses.replace(good, metadata=dataclasses.replace(md, band_count=4)),
        dataclasses.replace(good, metadata=shifted),
        dataclasses.replace(good, data=good.data[:2]),
        dataclasses.replace(good, data=tuple(b[:-1] for b in good.data)),
    ]
    for patch in cases:
        with pytest.raises(IncompatiblePatchError):
            write_composite_geotiff(base, out, patch)
    assert not out.exists()


def test_errors_do_not_leak_path_or_gdal(tmp_path: Path) -> None:
    bad = tmp_path / "not_a_tiff.tif"
    bad.write_bytes(b"nope")
    patch = None
    with pytest.raises(InvalidGeoTiffError) as info:
        write_composite_geotiff(bad, tmp_path / "o.tif", patch)  # type: ignore[arg-type]
    assert str(tmp_path) not in str(info.value)
    with pytest.raises(InvalidGeoTiffError):
        write_composite_geotiff(tmp_path / "missing.tif", tmp_path / "o.tif", patch)  # type: ignore[arg-type]


def test_writer_failure_mapped_without_gdal_text(base: Path, tmp_path: Path) -> None:
    class Failing(RasterioCompositeWriter):
        def write_composite(self, *_a: object, **_k: object) -> CompositeReadback:
            raise RuntimeError("CPLE_AppDefined " + str(tmp_path))

    with pytest.raises(CompositeWriteError) as info:
        write_composite_geotiff(
            base, tmp_path / "o.tif", _edited(base, (1, 1, 2, 2)), writer=Failing()
        )
    assert "CPLE" not in str(info.value) and str(tmp_path) not in str(info.value)
    assert info.value.code == "WRITE_FAILED"


def _imports(path: str) -> set[str]:
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


def test_application_does_not_import_engines() -> None:
    forbidden = {"rasterio", "pyproj", "numpy", "osgeo", "tempfile"}
    assert _imports(app_module.__file__ or "").isdisjoint(forbidden)


def test_engines_only_in_adapters() -> None:
    root = Path(app_module.__file__ or "").parents[1]
    for sub in ("application", "domain"):
        for f in (root / sub).glob("*.py"):
            assert _imports(str(f)).isdisjoint({"rasterio", "pyproj", "numpy", "osgeo"}), f
    assert "rasterio" in _imports(adapter.__file__ or "")


def test_base_is_only_opened_read_only() -> None:
    tree = ast.parse(Path(adapter.__file__ or "").read_text(encoding="utf-8"))
    modes = [
        ast.literal_eval(n.args[1])
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and ast.unparse(n.func) == "rasterio.open"
        and len(n.args) > 1
        and isinstance(n.args[1], ast.Constant)
    ]
    assert modes.count("w") == 1 and modes.count("r") >= 2
