"""GEO-0502 / AC-GEO-0502-FR-01: COG window read, overview and local transform.

The COG is generated in the test (tiled GTiff + build_overviews), seeded, no network.
"""

import ast
import json
from pathlib import Path

import numpy as np
import pytest
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.enums import Resampling  # type: ignore[import-untyped]
from rasterio.transform import Affine, from_origin  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0502_leitura_de_cog_por_janela import read_window
from contexts.raster.application import geo_0502_leitura_de_cog_por_janela as app_module
from contexts.raster.application.geo_0501_leitura_de_geotiff import MAX_BANDS, MAX_DIMENSION
from contexts.raster.application.geo_0502_leitura_de_cog_por_janela import MAX_WINDOW_SAMPLES
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    pixel_to_world,
    world_to_pixel,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidGeoTiffError,
    InvalidOverviewLevelError,
    InvalidWindowError,
    MissingCrsError,
    WindowReadError,
    WindowTooLargeError,
)
from contexts.raster.domain.screen_map_raster_pixel import AffineTransform

pytestmark = pytest.mark.geo
SEED = 502
W, H = 256, 192
TF = from_origin(500000.0, 7000000.0, 10.0, 10.0)
MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0502/manifest.json"


def _make_cog(path: Path, *, crs: str | None = "EPSG:32723", bands: int = 1) -> Path:
    rng = np.random.default_rng(SEED)
    data = rng.integers(1, 60000, size=(bands, H, W)).astype("uint16")
    kwargs: dict[str, object] = {"transform": TF}
    if crs is not None:
        kwargs["crs"] = CRS.from_string(crs)
    with rasterio.open(
        path, "w", driver="GTiff", width=W, height=H, count=bands, dtype="uint16",
        nodata=0, tiled=True, blockxsize=64, blockysize=64, **kwargs,
    ) as dst:  # fmt: skip
        dst.write(data)
        dst.build_overviews([2, 4], Resampling.nearest)
    return path


@pytest.fixture
def cog(tmp_path: Path) -> Path:
    return _make_cog(tmp_path / "cog.tif")


def _truth(
    path: Path, level: int | None, win: tuple[int, int, int, int], band: int = 1
) -> list[list[float]]:
    kw: dict[str, int] = {} if level is None else {"overview_level": level}
    with rasterio.open(path, **kw) as ds:
        c, r, w, h = win
        rows: list[list[float]] = (
            ds.read(band, window=((r, r + h), (c, c + w))).astype(float).tolist()
        )
        return rows


def test_manifest_is_synthetic() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert m["issue_id"] == "GEO-0502"
    assert m["generation"] == "synthetic_in_test" and m["files_on_disk"] == []
    assert m["network"] is False and m["seed"] == SEED
    assert m["window_budget"]["MAX_WINDOW_SAMPLES"] == MAX_WINDOW_SAMPLES


def test_fixture_is_real_tiled_cog_with_overviews(cog: Path) -> None:
    with rasterio.open(cog) as ds:
        assert ds.profile["tiled"] is True and ds.overviews(1) == [2, 4]


def test_full_resolution_window_data_and_transform(cog: Path) -> None:
    r = read_window(cog, 10, 20, 30, 40)
    assert r.data[0] == tuple(tuple(row) for row in _truth(cog, None, (10, 20, 30, 40)))
    assert r.decimation == 1 and r.overview_level is None and r.level_size == (W, H)
    assert r.transform.apply(0, 0) == (500100.0, 6999800.0)
    assert r.bounds == (500100.0, 6999400.0, 500400.0, 6999800.0)
    assert r.dtype == "uint16" and r.nodata == 0.0 and r.band_count == 1


def test_half_pixel_alignment_pixel_is_area(cog: Path) -> None:
    r = read_window(cog, 7, 5, 3, 2)
    # centre of the first window pixel == centre of base pixel (7, 5): no half-pixel shift
    assert r.transform.apply(0.5, 0.5) == (500000.0 + 7.5 * 10, 7000000.0 - 5.5 * 10)
    assert r.transform.apply(0.5, 0.5) == pixel_to_world(r.dataset.grid, (7, 5))
    assert world_to_pixel(r.dataset.grid, r.transform.apply(0.5, 0.5)) == (7, 5)
    assert world_to_pixel(r.dataset.grid, r.transform.apply(2.5, 1.5)) == (9, 6)


@pytest.mark.parametrize("level", [0, 1])
def test_overview_selected_by_level(cog: Path, level: int) -> None:
    factor = (2, 4)[level]
    win = (3, 2, 20, 10)
    r = read_window(cog, *win, overview_level=level)
    assert r.decimation == factor and r.level_size == (W // factor, H // factor)
    assert r.data[0] == tuple(tuple(row) for row in _truth(cog, level, win))
    assert r.transform.a == 10.0 * factor and r.transform.e == -10.0 * factor
    assert r.transform.apply(0, 0) == (500000.0 + 3 * 10.0 * factor, 7000000.0 - 2 * 10.0 * factor)
    # centre of overview pixel (3,2) equals centre of its footprint in base pixels
    base = AffineTransform.from_sequence(r.dataset.grid.transform)
    assert r.transform.apply(0.5, 0.5) == base.apply((3 + 0.5) * factor, (2 + 0.5) * factor)


def test_limit_first_and_last_window(cog: Path) -> None:
    first = read_window(cog, 0, 0, 1, 1)
    assert first.bounds == (500000.0, 6999990.0, 500010.0, 7000000.0)
    last = read_window(cog, W - 1, H - 1, 1, 1)
    assert last.data[0] == ((_truth(cog, None, (W - 1, H - 1, 1, 1))[0][0],),)
    assert last.bounds == (500000.0 + 2550.0, 7000000.0 - 1920.0, 500000.0 + 2560.0,
                           7000000.0 - 1910.0)  # fmt: skip
    whole = read_window(cog, 0, 0, W, H)
    assert whole.bounds == (500000.0, 7000000.0 - 1920.0, 500000.0 + 2560.0, 7000000.0)
    top = read_window(cog, 0, 0, 1, 1, overview_level=1)
    assert top.level_size == (64, 48)
    edge = read_window(cog, 63, 47, 1, 1, overview_level=1)
    assert edge.bounds == (500000.0 + 2520.0, 7000000.0 - 1920.0, 500000.0 + 2560.0,
                           7000000.0 - 1880.0)  # fmt: skip


def test_multiband_selection(tmp_path: Path) -> None:
    p = _make_cog(tmp_path / "rgb.tif", bands=3)
    r = read_window(p, 5, 6, 4, 3, bands=3)
    assert len(r.data) == 3 and r.band_count == 3
    for b in (1, 2, 3):
        assert r.data[b - 1] == tuple(tuple(row) for row in _truth(p, None, (5, 6, 4, 3), b))


def test_roundtrip_window_pixel_world_pixel(cog: Path) -> None:
    r = read_window(cog, 40, 30, 16, 16)
    for col, row in ((0.5, 0.5), (15.5, 15.5), (7.5, 3.5)):
        x, y = r.transform.apply(col, row)
        gc, gr = world_to_pixel(r.dataset.grid, (x, y))
        assert (gc, gr) == (40 + int(col), 30 + int(row))
        ic, ir = r.transform.invert(x, y)
        assert ic == pytest.approx(col)
        assert ir == pytest.approx(row)


@pytest.mark.parametrize(
    "args",
    [
        (-1, 0, 4, 4), (0, -1, 4, 4), (0, 0, 0, 4), (0, 0, 4, 0), (0, 0, -3, 4), (0, 0, 4, -3),
        (W, 0, 1, 1), (0, H, 1, 1), (W - 1, 0, 2, 1), (0, H - 1, 1, 2), (W + 5, H + 5, 4, 4),
        (0, 0, W + 1, 1), (0, 0, 1, H + 1),
    ],
)  # fmt: skip
def test_invalid_windows(cog: Path, args: tuple[int, int, int, int]) -> None:
    with pytest.raises(InvalidWindowError) as exc:
        read_window(cog, *args)
    assert str(cog) not in str(exc.value)


def test_window_outside_overview_level(cog: Path) -> None:
    with pytest.raises(InvalidWindowError):
        read_window(cog, 60, 0, 8, 1, overview_level=1)  # level is 64 wide
    with pytest.raises(InvalidWindowError):
        read_window(cog, W // 2, 0, 1, 1, overview_level=0)


@pytest.mark.parametrize("bad", [True, 1.5, float("nan"), float("inf"), "3", None])
def test_non_integer_window_values(cog: Path, bad: object) -> None:
    with pytest.raises(InvalidWindowError):
        read_window(cog, bad, 0, 4, 4)  # type: ignore[arg-type]
    with pytest.raises(InvalidWindowError):
        read_window(cog, 0, 0, bad, 4)  # type: ignore[arg-type]


def test_window_too_large_is_named_error_before_io(tmp_path: Path) -> None:
    # the file does not exist: size validation must fire before any file access
    with pytest.raises(WindowTooLargeError):
        read_window(tmp_path / "absent.tif", 0, 0, MAX_DIMENSION, MAX_DIMENSION)
    with pytest.raises(WindowTooLargeError):
        read_window(tmp_path / "absent.tif", 0, 0, 4097, 4096)
    with pytest.raises(WindowTooLargeError):
        read_window(tmp_path / "absent.tif", 0, 0, 2048, 2048, bands=5)
    with pytest.raises(InvalidWindowError):
        read_window(tmp_path / "absent.tif", -1, 0, 1, 1)


def test_budget_limit_edge_is_accepted(cog: Path) -> None:
    assert MAX_WINDOW_SAMPLES == 4096 * 4096
    assert read_window(cog, 0, 0, W, H).window.width == W


@pytest.mark.parametrize("level", [2, 3, -1, 99, 1.0, True, "0"])
def test_invalid_overview_level(cog: Path, level: object) -> None:
    with pytest.raises(InvalidOverviewLevelError):
        read_window(cog, 0, 0, 4, 4, overview_level=level)  # type: ignore[arg-type]


def test_no_overviews_means_any_level_is_invalid(tmp_path: Path) -> None:
    p = tmp_path / "plain.tif"
    with rasterio.open(p, "w", driver="GTiff", width=8, height=8, count=1, dtype="uint8",
                       crs=CRS.from_string("EPSG:32723"), transform=TF) as dst:  # fmt: skip
        dst.write(np.ones((1, 8, 8), dtype="uint8"))
    with pytest.raises(InvalidOverviewLevelError):
        read_window(p, 0, 0, 2, 2, overview_level=0)


@pytest.mark.parametrize("bands", [0, 2, MAX_BANDS + 1, -1])
def test_invalid_band_selection(cog: Path, bands: int) -> None:
    with pytest.raises(WindowReadError):
        read_window(cog, 0, 0, 4, 4, bands=bands)


def test_missing_crs_and_georeference(tmp_path: Path) -> None:
    with pytest.raises(MissingCrsError):
        read_window(_make_cog(tmp_path / "nocrs.tif", crs=None), 0, 0, 2, 2)


def test_rotated_grid_local_transform(tmp_path: Path) -> None:
    tf = Affine(10.0, 2.0, 500000.0, 1.0, -10.0, 7000000.0)
    p = tmp_path / "rot.tif"
    with rasterio.open(p, "w", driver="GTiff", width=16, height=16, count=1, dtype="uint8",
                       crs=CRS.from_string("EPSG:32723"), transform=tf) as dst:  # fmt: skip
        dst.write(np.ones((1, 16, 16), dtype="uint8"))
    r = read_window(p, 3, 4, 2, 2)
    assert r.dataset.grid.rotated is True
    assert r.transform.apply(0, 0) == (
        500000.0 + 10.0 * 3 + 2.0 * 4,
        7000000.0 + 1.0 * 3 - 10.0 * 4,
    )
    assert (r.transform.a, r.transform.b, r.transform.d, r.transform.e) == (10.0, 2.0, 1.0, -10.0)


def test_invalid_sources_do_not_leak(tmp_path: Path) -> None:
    bad = tmp_path / "bad.tif"
    bad.write_bytes(b"not a tiff")
    with pytest.raises(InvalidGeoTiffError) as exc:
        read_window(bad, 0, 0, 1, 1)
    assert str(tmp_path) not in str(exc.value)
    with pytest.raises(InvalidGeoTiffError):
        read_window(tmp_path / "missing.tif", 0, 0, 1, 1)
    with pytest.raises(InvalidGeoTiffError):
        read_window(tmp_path, 0, 0, 1, 1)


def test_symlink_rejected(cog: Path, tmp_path: Path) -> None:
    link = tmp_path / "link.tif"
    link.symlink_to(cog)
    with pytest.raises(InvalidGeoTiffError):
        read_window(link, 0, 0, 1, 1)
    with pytest.raises(InvalidGeoTiffError):
        read_window("remote\x00.tif", 0, 0, 1, 1)


def test_remote_path_is_not_a_local_file() -> None:
    with pytest.raises(InvalidGeoTiffError):
        read_window("/vsicurl/https://example.invalid/x.tif", 0, 0, 1, 1)
    with pytest.raises(InvalidGeoTiffError):
        read_window("https://example.invalid/x.tif", 0, 0, 1, 1)


def test_application_does_not_import_engines() -> None:
    tree = ast.parse(Path(app_module.__file__ or "").read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported.isdisjoint({"rasterio", "pyproj", "numpy", "osgeo"})
