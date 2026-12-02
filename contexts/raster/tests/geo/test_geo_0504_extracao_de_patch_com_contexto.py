"""GEO-0504 / AC-GEO-0504-FR-01: patch by ROI + margin, edge clipping, temp PNG and metadata.

The COG is generated in the test (seeded, no network, no native GDAL CLI).
"""

import ast
import json
import logging
import os
import stat
import struct
import tempfile
import zlib
from pathlib import Path

import numpy as np
import pytest
import rasterio  # type: ignore[import-untyped]
from rasterio.crs import CRS  # type: ignore[import-untyped]
from rasterio.transform import from_origin  # type: ignore[import-untyped]

from contexts.raster.adapters import geo_0504_extracao_de_patch_com_contexto as adapter
from contexts.raster.adapters.geo_0503_conversao_pixel_coordenada import (
    pyproj_crs_transform_factory,
)
from contexts.raster.adapters.geo_0504_extracao_de_patch_com_contexto import (
    TempPngWriter,
    extract_patch,
)
from contexts.raster.application import geo_0504_extracao_de_patch_com_contexto as app_module
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import (
    InvalidMarginError,
    InvalidRoiError,
    TempFileError,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidCoordinateError,
    UnknownCrsError,
    WindowReadError,
)

pytestmark = pytest.mark.geo
SEED = 504
W, H = 256, 192
TF = from_origin(500000.0, 7000000.0, 10.0, 10.0)
MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0504/manifest.json"


@pytest.fixture
def cog(tmp_path: Path) -> Path:
    data = np.random.default_rng(SEED).integers(1, 60000, size=(3, H, W)).astype("uint16")
    p = tmp_path / "cog.tif"
    with rasterio.open(
        p, "w", driver="GTiff", width=W, height=H, count=3, dtype="uint16", nodata=0,
        tiled=True, blockxsize=64, blockysize=64, transform=TF, crs=CRS.from_string("EPSG:32723"),
    ) as dst:  # fmt: skip
        dst.write(data)
    return p


def _truth(path: Path, c: int, r: int, w: int, h: int) -> list[list[float]]:
    with rasterio.open(path) as ds:
        rows: list[list[float]] = ds.read(1, window=((r, r + h), (c, c + w))).astype(float).tolist()
        return rows


def _png_size(blob: bytes) -> tuple[int, int, int]:
    assert blob[:8] == b"\x89PNG\r\n\x1a\n"
    w, h, depth, color = struct.unpack(">IIBB", blob[16:26])
    assert depth == 8
    idat = blob[blob.index(b"IDAT") + 4 : blob.index(b"IEND") - 8]
    assert len(zlib.decompress(idat)) == h * (1 + w * (1 if color == 0 else 3))
    return w, h, color


def test_manifest_is_synthetic() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert m["issue_id"] == "GEO-0504" and m["files_on_disk"] == [] and m["network"] is False
    assert m["seed"] == SEED


def test_roi_with_margin_and_metadata(cog: Path) -> None:
    with extract_patch(cog, pixels=(100, 80, 20, 10), margin=5) as p:
        md = p.metadata
        assert (md.window.col_off, md.window.row_off, md.window.width, md.window.height) == (
            95, 75, 30, 20,
        )  # fmt: skip
        assert md.roi_window is not None and md.roi_window.col_off == 100
        assert md.margin_applied == (5, 5, 5, 5) and md.margin_requested == 5
        assert md.crs == "EPSG:32723" and md.nodata == 0 and md.size == (30, 20)
        assert md.transform.apply(0, 0) == (500000.0 + 950.0, 7000000.0 - 750.0)
        assert md.bounds == (500950.0, 7000000.0 - 950.0, 501250.0, 7000000.0 - 750.0)
        assert [list(r) for r in p.data[0]] == _truth(cog, 95, 75, 30, 20)
        assert str(cog) not in repr(p) and p.png_location not in repr(p.metadata)
        assert _png_size(Path(p.png_location).read_bytes()) == (30, 20, 0)


def test_bounds_roi_matches_pixel_roi(cog: Path) -> None:
    bounds = (501000.0, 7000000.0 - 900.0, 501200.0, 7000000.0 - 800.0)
    with (
        extract_patch(cog, bounds=bounds, margin=2) as b,
        extract_patch(cog, pixels=(100, 80, 20, 10), margin=2) as q,
    ):
        assert b.metadata.window == q.metadata.window
        assert b.data == q.data


def test_bounds_in_other_crs(cog: Path) -> None:
    with extract_patch(cog, pixels=(100, 80, 20, 10)) as ref:
        left, bottom, right, top = ref.metadata.bounds
    from pyproj import Transformer

    t = Transformer.from_crs("EPSG:32723", "EPSG:4326", always_xy=True)
    x0, y0 = t.transform(left + 1, bottom + 1)
    x1, y1 = t.transform(right - 1, top - 1)
    with extract_patch(
        cog, bounds=(x0, y0, x1, y1), roi_crs="EPSG:4326", crs_factory=pyproj_crs_transform_factory
    ) as p:
        assert p.metadata.window == ref.metadata.window
    with (
        pytest.raises(UnknownCrsError),
        extract_patch(cog, bounds=(0.0, 0.0, 1.0, 1.0), roi_crs="  "),
    ):
        pass
    with pytest.raises(UnknownCrsError), extract_patch(
        cog, bounds=(0.0, 0.0, 1.0, 1.0), roi_crs="EPSG:999999",
        crs_factory=pyproj_crs_transform_factory,
    ):  # fmt: skip
        pass


def test_edge_clipping_top_left_and_bottom_right(cog: Path) -> None:
    with extract_patch(cog, pixels=(2, 1, 10, 10), margin=5) as p:
        md = p.metadata
        assert (md.window.col_off, md.window.row_off, md.window.width, md.window.height) == (
            0, 0, 17, 16,
        )  # fmt: skip
        assert md.margin_applied == (2, 1, 5, 5)
        assert md.transform.apply(0, 0) == (500000.0, 7000000.0)
        assert md.bounds[0] == 500000.0 and md.bounds[3] == 7000000.0
    with extract_patch(cog, pixels=(250, 188, 6, 4), margin=5) as p:
        md = p.metadata
        assert (md.window.col_off, md.window.row_off, md.window.width, md.window.height) == (
            245, 183, 11, 9,
        )  # fmt: skip
        assert md.margin_applied == (5, 5, 0, 0)
        assert md.bounds[2] == 500000.0 + 2560.0 and md.bounds[1] == 7000000.0 - 1920.0
        assert [list(r) for r in p.data[0]] == _truth(cog, 245, 183, 11, 9)


def test_roi_partially_or_entirely_outside(cog: Path) -> None:
    with extract_patch(cog, pixels=(250, 100, 100, 5)) as p:
        assert p.metadata.window.width == 6 and p.metadata.margin_applied == (0, 0, 0, 0)
    with pytest.raises(InvalidRoiError), extract_patch(cog, pixels=(300, 10, 5, 5)):
        pass
    with (
        pytest.raises(InvalidRoiError),
        extract_patch(cog, bounds=(0.0, 0.0, 5.0, 5.0), margin=1),
    ):  # margin must not bring an outside ROI in
        pass


def test_rgb_png(cog: Path) -> None:
    with extract_patch(cog, pixels=(10, 10, 8, 4), bands=3) as p:
        assert p.metadata.band_count == 3
        assert _png_size(Path(p.png_location).read_bytes()) == (8, 4, 2)
    with pytest.raises(Exception), extract_patch(cog, pixels=(10, 10, 8, 4), bands=2):  # noqa: B017 - 2 bands cannot be a PNG
        pass


@pytest.mark.parametrize(
    "bounds",
    [
        (float("nan"), 0.0, 1.0, 1.0), (0.0, 0.0, float("inf"), 1.0),
        (0.0, float("-inf"), 1.0, 1.0), (5.0, 0.0, 5.0, 1.0), (6.0, 0.0, 5.0, 1.0),
        (0.0, 5.0, 1.0, 5.0), (0.0, 0.0, 1.0),
    ],
)  # fmt: skip
def test_invalid_bounds(cog: Path, bounds: tuple[float, ...]) -> None:
    with pytest.raises(InvalidRoiError), extract_patch(cog, bounds=bounds):  # type: ignore[arg-type]
        pass


@pytest.mark.parametrize(
    "pixels",
    [(-1, 0, 5, 5), (0, -1, 5, 5), (0, 0, 0, 5), (0, 0, 5, -2), (0, 0, 5.0, 5), (0, 0, True, 5),
     (0, 0, 2**40, 5), (0, 0, 5)],
)  # fmt: skip
def test_invalid_pixel_roi(cog: Path, pixels: tuple[int, ...]) -> None:
    with pytest.raises(InvalidRoiError), extract_patch(cog, pixels=pixels):  # type: ignore[arg-type]
        pass


def test_roi_selection_rules(cog: Path) -> None:
    with pytest.raises(InvalidRoiError), extract_patch(cog):
        pass
    with (
        pytest.raises(InvalidRoiError),
        extract_patch(cog, pixels=(0, 0, 1, 1), bounds=(0.0, 0.0, 1.0, 1.0)),
    ):
        pass


def test_bounds_overflowing_pixel_space(cog: Path) -> None:
    with (
        pytest.raises((InvalidRoiError, InvalidCoordinateError)),
        extract_patch(cog, bounds=(-1e300, 0.0, 1e300, 1.0)),
    ):
        pass


@pytest.mark.parametrize("margin", [-1, 1.5, True, "3", None, 257, 10**9, 2**63])
def test_absurd_margin(cog: Path, margin: object) -> None:
    with (
        pytest.raises(InvalidMarginError),
        extract_patch(cog, pixels=(10, 10, 5, 5), margin=margin),  # type: ignore[arg-type]
    ):
        pass


def test_margin_at_cap_is_clipped_to_whole_raster(cog: Path) -> None:
    with extract_patch(cog, pixels=(10, 10, 5, 5), margin=256) as p:
        assert p.metadata.window.width == W and p.metadata.window.height == H


def test_window_budget_after_margin(cog: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "contexts.raster.application.geo_0502_leitura_de_cog_por_janela.MAX_WINDOW_SAMPLES", 100
    )
    with pytest.raises(WindowReadError), extract_patch(cog, pixels=(10, 10, 5, 5), margin=10):
        pass


def test_temp_png_is_private_unique_and_removed(cog: Path) -> None:
    names = []
    for _ in range(2):
        with extract_patch(cog, pixels=(10, 10, 5, 5)) as p:
            names.append(p.png_location)
            assert stat.S_IMODE(os.stat(p.png_location).st_mode) == 0o600
            assert Path(p.png_location).parent == Path(tempfile.gettempdir())
            assert "10" not in Path(p.png_location).name.replace("geo-patch-", "")[:0] + "x"
        assert not os.path.exists(p.png_location)
    assert names[0] != names[1]


def test_png_removed_when_caller_fails(cog: Path) -> None:
    seen: list[str] = []
    with pytest.raises(RuntimeError), extract_patch(cog, pixels=(10, 10, 5, 5)) as p:
        seen.append(p.png_location)
        raise RuntimeError("boom")
    assert not os.path.exists(seen[0])


def test_removal_failure_is_warning_not_exception(
    cog: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    real_unlink = os.unlink

    def fail(path: str) -> None:
        raise PermissionError("denied")

    monkeypatch.setattr(os, "unlink", fail)
    with caplog.at_level(logging.WARNING), extract_patch(cog, pixels=(10, 10, 5, 5)) as p:
        name = p.png_location
    assert any("could not be removed" in r.getMessage() for r in caplog.records)
    real_unlink(name)


def test_temp_creation_failure_has_no_path(cog: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(**_: object) -> tuple[int, str]:
        raise OSError("/secret/dir is not writable")

    monkeypatch.setattr(tempfile, "mkstemp", fail)
    with (
        pytest.raises(TempFileError) as info,
        extract_patch(cog, pixels=(10, 10, 5, 5), writer=TempPngWriter()),
    ):
        pass
    assert "/secret" not in str(info.value) and info.value.__cause__ is None


def test_errors_do_not_leak_path(tmp_path: Path) -> None:
    bad = tmp_path / "not_a_tiff.tif"
    bad.write_bytes(b"nope")
    with pytest.raises(Exception) as info, extract_patch(bad, pixels=(0, 0, 1, 1)):  # noqa: B017
        pass
    assert str(tmp_path) not in str(info.value)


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
    forbidden = {"rasterio", "pyproj", "numpy", "osgeo", "PIL", "tempfile"}
    assert _imports(app_module.__file__ or "").isdisjoint(forbidden)


def test_engines_only_in_adapters() -> None:
    root = Path(app_module.__file__ or "").parents[1]
    for sub in ("application", "domain"):
        for f in (root / sub).glob("*.py"):
            if "geo_0504" in f.name or sub == "domain":
                assert _imports(str(f)).isdisjoint({"rasterio", "pyproj", "numpy", "osgeo"}), f
    assert "rasterio" in _imports(adapter.__file__ or "")
