"""Exercise the capture validator against a synthetic COG and known CRS pairs."""

import ast
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import rasterio  # type: ignore[import-untyped]
from rasterio.shutil import copy  # type: ignore[import-untyped]
from rasterio.transform import Affine  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0502_leitura_de_cog_por_janela import RasterioWindowSource
from contexts.raster.adapters.geo_0504_extracao_de_patch_com_contexto import TempPngWriter
from contexts.raster.adapters.geo_0506_capturevalidator_geoespacial import PyprojCaptureCrs
from contexts.raster.application import geo_0506_capturevalidator_geoespacial as capture
from contexts.raster.application.geo_0503_conversao_pixel_coordenada import (
    COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES,
    convert_coordinate,
    roundtrip_coordinate,
)
from contexts.raster.application.geo_0504_extracao_de_patch_com_contexto import MAX_PIXEL_INDEX
from contexts.raster.domain import geospatial_reference as domain
from contexts.raster.domain.geospatial_reference import GridSpec, PatchSpec

pytestmark = pytest.mark.geo

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = ROOT / "tests/fixtures/geo/geo-0506/manifest.json"
GRID = GridSpec("EPSG:4326", (0.01, 0, 10, 0, -0.01, 50), 5000, 5000, False)
VALID_PIXELS = (0, 0, 2, 2)


@pytest.fixture
def validator() -> capture.CaptureValidator:
    return capture.CaptureValidator(PyprojCaptureCrs())


def test_cog_capture_and_patch_metadata(
    validator: capture.CaptureValidator, tmp_path: Path
) -> None:
    fixture = json.loads(MANIFEST.read_text())
    spec = fixture["raster"]
    source_path = tmp_path / "source.tif"
    cog_path = tmp_path / "capture.tif"
    with rasterio.open(
        source_path,
        "w",
        driver="GTiff",
        width=spec["width"],
        height=spec["height"],
        count=1,
        dtype="uint8",
        nodata=spec["nodata"],
        crs=spec["crs"],
        transform=Affine(*spec["transform"]),
    ):
        pass
    copy(source_path, cog_path, driver="COG")
    case = fixture["case"]
    with rasterio.open(cog_path) as raster:
        assert raster.tags(ns="IMAGE_STRUCTURE")["LAYOUT"] == "COG"
        source = RasterioWindowSource(raster, str(cog_path))
        grid = GridSpec(raster.crs.to_wkt(), source.transform, source.width, source.height, False)
        assert validator.validate(grid, bounds=tuple(case["bounds"])) == tuple(case["pixels"])
        with pytest.raises(domain.MissingEpsgError):
            validator.validate(grid, pixels=VALID_PIXELS, require_epsg=True)
        with validator.capture(
            source, TempPngWriter(), pixels=tuple(case["pixels"]), require_epsg=True
        ) as patch:
            assert patch.metadata.crs == spec["crs"]
            assert patch.metadata.window == PatchSpec(*case["pixels"])
            assert patch.metadata.bounds == pytest.approx(case["bounds"])
            assert vars(patch.metadata.transform) == pytest.approx(
                dict(zip("abcdef", case["transform"], strict=True))
            )
            assert patch.metadata.nodata == spec["nodata"]
            artifact = Path(patch.png_location)
            assert artifact.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        assert not artifact.exists()


@pytest.mark.parametrize("crs", ["EPSG:999999", 'GEOGCRS["malformed WKT"', "", "\0EPSG:4326"])
def test_invalid_crs_is_redacted(validator: capture.CaptureValidator, crs: str) -> None:
    with pytest.raises(domain.InvalidCaptureCrsError, match="^invalid capture CRS$") as error:
        validator.validate(replace(GRID, crs=crs), pixels=VALID_PIXELS)
    assert error.value.__context__ is None


@pytest.mark.parametrize("crs", ["epsg:4326", "EPSG: 4326", "+proj=longlat +datum=WGS84"])
def test_explicit_epsg_required(validator: capture.CaptureValidator, crs: str) -> None:
    with pytest.raises(domain.MissingEpsgError):
        validator.validate(replace(GRID, crs=crs), pixels=VALID_PIXELS, require_epsg=True)


def test_invalid_roi_crs(validator: capture.CaptureValidator) -> None:
    with pytest.raises(domain.InvalidCaptureCrsError):
        validator.validate(GRID, bounds=(10, 49, 11, 50), roi_crs="EPSG:999999")


@pytest.mark.parametrize("scale", [0, float("nan"), float("inf")])
def test_invalid_affine(validator: capture.CaptureValidator, scale: float) -> None:
    with pytest.raises(domain.InvalidCaptureTransformError):
        validator.validate(
            replace(GRID, transform=(scale, 0, 10, 0, -0.01, 50)), pixels=VALID_PIXELS
        )


def test_rotated_grid(validator: capture.CaptureValidator) -> None:
    grid = replace(GRID, transform=(0.01, 0.01, 10, 0, -0.01, 50), rotated=True)
    with pytest.raises(domain.RotatedMapError):
        validator.validate(grid, pixels=VALID_PIXELS)


@pytest.mark.parametrize(
    "pixels",
    [
        (0, 0, 0, 1),
        (0, 0, 1, -1),
        (0, 0, float("nan"), 2),
        (0, 0, 1, float("inf")),
        (5000, 0, 1, 1),
        (),
    ],
)
def test_empty_or_invalid_pixel_roi(validator: capture.CaptureValidator, pixels: Any) -> None:
    with pytest.raises(domain.RoiWithoutAreaError):
        validator.validate(GRID, pixels=pixels)


@pytest.mark.parametrize(
    "bounds",
    [
        (10, 48, 10, 49),
        (11, 49, 10, 50),
        (10, 50, 11, 49),
        (10, 49, float("nan"), 50),
        (10, 49, 11, float("inf")),
        (10, 90, 11, 91),
    ],
)
def test_empty_or_invalid_bounds(validator: capture.CaptureValidator, bounds: Any) -> None:
    with pytest.raises(domain.RoiWithoutAreaError):
        validator.validate(GRID, bounds=bounds)


def test_area_and_index_limits(validator: capture.CaptureValidator) -> None:
    assert validator.validate(GRID, pixels=(0, 0, 4096, 4096)) == (0, 0, 4096, 4096)
    with pytest.raises(domain.RoiTooLargeError):
        validator.validate(GRID, pixels=(0, 0, 4097, 4096))
    with pytest.raises(domain.RoiTooLargeError):
        validator.validate(GRID, pixels=(MAX_PIXEL_INDEX, 0, 1, 1))
    with pytest.raises(domain.RoiTooLargeError):
        validator.validate(GRID, pixels=(0, 0, 2**63, 2**63))
    grid = replace(GRID, transform=(0.0078125, 0, 10, 0, -0.0078125, 50))
    assert validator.validate(grid, bounds=(10, 18, 42, 50)) == (0, 0, 4096, 4096)
    with pytest.raises(domain.RoiTooLargeError):
        validator.validate(grid, bounds=(10, 18, 42.0078125, 50))


@pytest.mark.parametrize("strategy", ["NOT_APPLICABLE", "invalid", "SPLIT", "WRAP"])
def test_antimeridian_strategy(validator: capture.CaptureValidator, strategy: str) -> None:
    grid = replace(GRID, transform=(1, 0, 179, 0, -1, 10))
    if strategy in ("SPLIT", "WRAP"):
        assert validator.validate(grid, pixels=VALID_PIXELS, antimeridian_strategy=strategy)
    else:
        with pytest.raises(domain.AntimeridianError):
            validator.validate(grid, pixels=VALID_PIXELS, antimeridian_strategy=strategy)


@pytest.mark.parametrize("strategy", ["NOT_APPLICABLE", "invalid", "LOCAL_PROJECTED_CRS", "REJECT"])
def test_polar_strategy(validator: capture.CaptureValidator, strategy: str) -> None:
    grid = replace(GRID, transform=(1, 0, 10, 0, -1, 85))
    if strategy == "LOCAL_PROJECTED_CRS":
        assert validator.validate(grid, pixels=VALID_PIXELS, polar_strategy=strategy)
    else:
        with pytest.raises(domain.PolarLatitudeError):
            validator.validate(grid, pixels=VALID_PIXELS, polar_strategy=strategy)


def test_projected_antimeridian_is_detected_after_conversion(
    validator: capture.CaptureValidator,
) -> None:
    grid = GridSpec("EPSG:3857", (100_000, 0, 19_950_000, 0, -100_000, 0), 20, 20, False)
    with pytest.raises(domain.AntimeridianError):
        validator.validate(grid, pixels=VALID_PIXELS)


def test_projected_roi_bounds_are_mapped_into_the_raster(
    validator: capture.CaptureValidator,
) -> None:
    crs = PyprojCaptureCrs()
    left, bottom = convert_coordinate(crs, "EPSG:4326", "EPSG:3857", (10.002, 49.982))
    right, top = convert_coordinate(crs, "EPSG:4326", "EPSG:3857", (10.018, 49.998))
    assert (
        validator.validate(
            GRID, bounds=(left, bottom, right, top), roi_crs="EPSG:3857", require_epsg=True
        )
        == VALID_PIXELS
    )


def test_crs_roundtrip_and_transformer_reuse() -> None:
    crs = PyprojCaptureCrs()
    src = crs.canonicalize("epsg:4326")
    dst = crs.canonicalize("EPSG:32632")
    assert src == "EPSG:4326"
    coord = (11.0, 48.0)
    projected = convert_coordinate(crs, src, dst, coord)
    assert projected == pytest.approx((649187.874961, 5318235.613882))
    assert crs(src, dst) is PyprojCaptureCrs()(crs.canonicalize("EPSG:4326"), dst)
    assert roundtrip_coordinate(crs, src, dst, coord) == pytest.approx(
        coord, abs=COORDINATE_ROUNDTRIP_TOLERANCE_DEGREES, rel=0
    )


@pytest.mark.parametrize("module", [capture, domain])
def test_core_does_not_import_geospatial_backends(module: Any) -> None:
    tree = ast.parse(Path(module.__file__).read_text())
    imports = [
        name
        for node in ast.walk(tree)
        for name in (
            [alias.name for alias in node.names]
            if isinstance(node, ast.Import)
            else [node.module or ""]
            if isinstance(node, ast.ImportFrom)
            else []
        )
    ]
    assert {"numpy", "pyproj", "rasterio"}.isdisjoint(name.split(".", 1)[0] for name in imports)
    assert all(not name.startswith("contexts.raster.adapters") for name in imports)
