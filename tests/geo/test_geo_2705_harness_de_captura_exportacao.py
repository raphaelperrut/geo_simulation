"""GEO-2705@0.2 environmental smoke, using synthetic rasters and native GDAL."""

import ctypes as c
import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from ctypes.util import find_library
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

pytestmark = pytest.mark.geo

GLOBAL_GRID = (-180.0, 22.5, 0.0, 90.0, 0.0, -22.5)
NODATA = 255
PIXELS = bytes([NODATA, *range(1, 128)])


class GdalError(RuntimeError):
    pass


@pytest.fixture(scope="module")
def gdal(request: pytest.FixtureRequest) -> c.CDLL:
    library = os.environ.get("GDAL_LIBRARY_PATH") or find_library("gdal")
    if not library:
        reason = "Native GDAL is unavailable; load a provisioned library with GDAL_LIBRARY_PATH."
        if request.config.getoption("markexpr") or request.config.getoption("file_or_dir"):
            pytest.fail(reason)
        pytest.skip(reason + " Run pytest -m geo to enforce the geospatial prerequisite.")
    lib = c.CDLL(library)
    handle, string = c.c_void_p, c.c_char_p
    argv = c.POINTER(string)
    signatures = {
        "GDALAllRegister": (None, []),
        "GDALVersionInfo": (string, [string]),
        "GDALOpen": (handle, [string, c.c_int]),
        "GDALClose": (None, [handle]),
        "GDALTranslateOptionsNew": (handle, [argv, handle]),
        "GDALTranslateOptionsFree": (None, [handle]),
        "GDALTranslate": (handle, [string, handle, handle, c.POINTER(c.c_int)]),
        "GDALInfoOptionsNew": (handle, [argv, handle]),
        "GDALInfoOptionsFree": (None, [handle]),
        "GDALInfo": (handle, [handle, handle]),
        "GDALGetSpatialRef": (handle, [handle]),
        "OSRGetAuthorityName": (string, [handle, string]),
        "OSRGetAuthorityCode": (string, [handle, string]),
        "CPLGetLastErrorMsg": (string, []),
        "VSIFree": (None, [handle]),
        "VSIGetMemFileBuffer": (handle, [string, c.POINTER(c.c_uint64), c.c_int]),
        "VSIUnlink": (c.c_int, [string]),
    }
    for name, (restype, argtypes) in signatures.items():
        function = getattr(lib, name)
        function.restype = restype
        function.argtypes = argtypes
    lib.GDALAllRegister()
    print(json.dumps({"gdal_version": lib.GDALVersionInfo(b"RELEASE_NAME").decode()}))
    return lib


def arguments(*args: str) -> c.Array[c.c_char_p]:
    return (c.c_char_p * (len(args) + 1))(*(arg.encode() for arg in args), None)


def require_handle(gdal: c.CDLL, value: int | None, operation: str) -> int:
    if value is None:
        raise GdalError(f"{operation}: {gdal.CPLGetLastErrorMsg().decode()}")
    return value


@contextmanager
def dataset(gdal: c.CDLL, path: Path) -> Iterator[int]:
    handle = require_handle(gdal, gdal.GDALOpen(os.fsencode(path), 0), f"open {path.name}")
    try:
        yield handle
    finally:
        gdal.GDALClose(handle)


def write_geotiff(gdal: c.CDLL, source: Path, destination: Path, *args: str) -> None:
    options = require_handle(
        gdal, gdal.GDALTranslateOptionsNew(arguments("-of", "GTiff", *args), None), "options"
    )
    try:
        with dataset(gdal, source) as raster:
            output = require_handle(
                gdal,
                gdal.GDALTranslate(os.fsencode(destination), raster, options, None),
                f"write {destination.name}",
            )
            gdal.GDALClose(output)
    finally:
        gdal.GDALTranslateOptionsFree(options)


def inspect(gdal: c.CDLL, path: Path) -> dict[str, Any]:
    options = require_handle(
        gdal, gdal.GDALInfoOptionsNew(arguments("-json", "-checksum"), None), "info options"
    )
    try:
        with dataset(gdal, path) as raster:
            srs = require_handle(gdal, gdal.GDALGetSpatialRef(raster), "read CRS")
            authority = gdal.OSRGetAuthorityName(srs, None).decode()
            code = gdal.OSRGetAuthorityCode(srs, None).decode()
            report = require_handle(gdal, gdal.GDALInfo(raster, options), "raster info")
            try:
                info = json.loads(c.string_at(report))
            finally:
                gdal.VSIFree(report)
    finally:
        gdal.GDALInfoOptionsFree(options)
    corners = info["cornerCoordinates"]
    edges = [corners[name] for name in ("upperLeft", "upperRight", "lowerLeft", "lowerRight")]
    xs, ys = zip(*edges, strict=True)
    (band,) = info["bands"]
    return {
        "driver": info["driverShortName"],
        "crs": f"{authority}:{code}",
        "transform": info["geoTransform"],
        "bounds": [min(xs), min(ys), max(xs), max(ys)],
        "size": info["size"],
        "nodata": band["noDataValue"],
        "dtype": band["type"],
        "pixel_checksum": band["checksum"],
    }


def raster_fixture(path: Path, transform: tuple[float, ...]) -> Path:
    path.write_text(
        f"""<VRTDataset rasterXSize="16" rasterYSize="8">
  <SRS dataAxisToSRSAxisMapping="2,1">EPSG:4326</SRS>
  <GeoTransform>{", ".join(map(str, transform))}</GeoTransform>
  <VRTRasterBand dataType="Byte" band="1">
    <NoDataValue>{NODATA}</NoDataValue>
    <SimpleSource>
      <SourceFilename relativeToVRT="1">base.pgm</SourceFilename>
      <SourceBand>1</SourceBand>
    </SimpleSource>
  </VRTRasterBand>
</VRTDataset>
""",
        encoding="utf-8",
    )
    return path


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def base(tmp_path: Path) -> Iterator[Path]:
    pixels = tmp_path / "base.pgm"
    pixels.write_bytes(b"P5\n16 8\n255\n" + PIXELS)
    raster = raster_fixture(tmp_path / "base.vrt", GLOBAL_GRID)
    original = {path: digest(path) for path in (pixels, raster)}
    yield raster
    assert {path: digest(path) for path in original} == original


def check_export(
    gdal: c.CDLL,
    artifact: Path,
    source: Path,
    transform: tuple[float, ...],
    bounds: tuple[float, ...],
    size: tuple[int, int],
    *,
    writer: str = "direct",
) -> dict[str, Any]:
    expected = {
        "driver": "GTiff",
        "crs": "EPSG:4326",
        "transform": list(transform),
        "bounds": list(bounds),
        "size": list(size),
        "nodata": NODATA,
        "dtype": "Byte",
    }
    observed = inspect(gdal, artifact)
    assert {key: observed[key] for key in expected} == expected
    with artifact.open("rb") as exported:
        assert exported.read(4) in (b"II*\x00", b"MM\x00*")
        exported.seek(0)
        artifact_hash = sha256(exported.read()).hexdigest()
    print(
        json.dumps(
            {
                "artifact": artifact.name,
                "sha256": artifact_hash,
                "writer": writer,
                "inputs": {
                    path.name: digest(path) for path in (source, source.with_name("base.pgm"))
                },
                "expected": expected,
                "observed": observed,
            }
        )
    )
    return observed


def test_invalid_crs(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    artifact = tmp_path / "invalid-crs.tif"
    with pytest.raises(GdalError, match="Failed to process SRS") as rejection:
        write_geotiff(gdal, base, artifact, "-a_srs", "EPSG:999999")
    assert not artifact.exists()
    print(json.dumps({"expected": "reject unknown EPSG", "observed": str(rejection.value)}))


def test_rotation(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    grid = (10.0, 0.5, 0.25, 40.0, -0.25, -0.5)
    rotated = raster_fixture(base.with_name("rotated.vrt"), grid)
    artifact = tmp_path / "rotation.tif"
    write_geotiff(gdal, rotated, artifact)
    result = check_export(gdal, artifact, rotated, grid, (10, 32, 20, 40), (16, 8))
    assert result["pixel_checksum"] == inspect(gdal, base)["pixel_checksum"]
    rotated.unlink()
    assert inspect(gdal, base)["transform"] == list(GLOBAL_GRID)


def test_antimeridian(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    # One synthetic ROI [157.5°, 202.5°], exported as two windows in [-180°, 180°].
    east, west = tmp_path / "antimeridian-east.tif", tmp_path / "antimeridian-west.tif"
    write_geotiff(gdal, base, east, "-srcwin", "15", "3", "1", "2")
    write_geotiff(gdal, base, west, "-srcwin", "0", "3", "1", "2")
    east_result = check_export(
        gdal, east, base, (157.5, 22.5, 0, 22.5, 0, -22.5), (157.5, -22.5, 180, 22.5), (1, 2)
    )
    west_result = check_export(
        gdal, west, base, (-180, 22.5, 0, 22.5, 0, -22.5), (-180, -22.5, -157.5, 22.5), (1, 2)
    )
    assert east_result["bounds"][2] == west_result["bounds"][0] + 360
    assert east_result["pixel_checksum"] != west_result["pixel_checksum"]


def test_polar(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    north, south = tmp_path / "north-pole.tif", tmp_path / "south-pole.tif"
    write_geotiff(gdal, base, north, "-projwin", "-22.5", "90", "22.5", "67.5", "-epo")
    write_geotiff(gdal, base, south, "-projwin", "-22.5", "-67.5", "22.5", "-90", "-epo")
    check_export(gdal, north, base, (-22.5, 22.5, 0, 90, 0, -22.5), (-22.5, 67.5, 22.5, 90), (2, 1))
    check_export(
        gdal, south, base, (-22.5, 22.5, 0, -67.5, 0, -22.5), (-22.5, -90, 22.5, -67.5), (2, 1)
    )
    for upper, lower in (("112.5", "67.5"), ("-67.5", "-112.5")):
        artifact = tmp_path / f"beyond-pole-{upper}.tif"
        with pytest.raises(GdalError, match=r"outside (source )?raster extent") as rejection:
            write_geotiff(gdal, base, artifact, "-projwin", "-22.5", upper, "22.5", lower, "-epo")
        assert not artifact.exists()
        print(
            json.dumps(
                {
                    "expected": "reject ROI outside latitude [-90, 90]",
                    "observed": str(rejection.value),
                }
            )
        )


def test_large_roi(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    artifact = tmp_path / "large-roi.tif"
    write_geotiff(gdal, base, artifact, "-srcwin", "1", "1", "14", "6")
    check_export(
        gdal,
        artifact,
        base,
        (-157.5, 22.5, 0, 67.5, 0, -22.5),
        (-157.5, -67.5, 157.5, 67.5),
        (14, 6),
    )


def test_small_roi(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    artifact = tmp_path / "small-roi.tif"
    write_geotiff(gdal, base, artifact, "-srcwin", "0", "0", "1", "1")
    check_export(gdal, artifact, base, GLOBAL_GRID, (-180, 67.5, -157.5, 90), (1, 1))


def test_geotiff_writer(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    artifact = tmp_path / "writer.tif"
    write_geotiff(gdal, base, artifact)
    result = check_export(gdal, artifact, base, GLOBAL_GRID, (-180, -90, 180, 90), (16, 8))
    assert result["pixel_checksum"] == inspect(gdal, base)["pixel_checksum"]


def test_fallback(gdal: c.CDLL, base: Path, tmp_path: Path) -> None:
    blocked_parent = tmp_path / "blocked"
    blocked_parent.write_bytes(b"a file where the primary writer requires a directory")
    primary = blocked_parent / "primary.tif"
    alternate = tmp_path / "fallback.tif"
    try:
        write_geotiff(gdal, base, primary)
    except GdalError as failure:
        assert "Not a directory" in str(failure)
        print(json.dumps({"expected": "primary path fails", "observed": str(failure)}))
        memory = Path("/vsimem") / f"geo-2705-{uuid4().hex}.tif"
        try:
            write_geotiff(gdal, base, memory)
            length = c.c_uint64()
            address = require_handle(
                gdal,
                gdal.VSIGetMemFileBuffer(os.fsencode(memory), c.byref(length), 0),
                "read buffer",
            )
            payload = c.string_at(address, length.value)
            alternate.write_bytes(payload)
        finally:
            gdal.VSIUnlink(os.fsencode(memory))
    else:
        pytest.fail("The primary writer unexpectedly succeeded")
    assert not primary.exists()
    observed = check_export(
        gdal, alternate, base, GLOBAL_GRID, (-180, -90, 180, 90), (16, 8), writer="/vsimem"
    )
    assert observed["pixel_checksum"] == inspect(gdal, base)["pixel_checksum"]
    assert digest(alternate) == sha256(payload).hexdigest()
    alternate.unlink()
    assert not alternate.exists()
    print(json.dumps({"expected": "discard derived artifact", "observed": "rollback completed"}))
