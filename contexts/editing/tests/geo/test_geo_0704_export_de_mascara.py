"""Verify actual GEO-0704 exports using generated binary masks."""

import hashlib
import json
import stat
import struct
import tempfile
import zlib
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any, BinaryIO

import pytest
import rasterio  # type: ignore[import-untyped]

from contexts.editing.adapters import geo_0704_png
from contexts.editing.adapters.geo_0704_geotiff import RasterioMaskGeoTiffWriter
from contexts.editing.adapters.geo_0704_png import StdlibMaskPngWriter
from contexts.editing.adapters.geo_0704_temp_session import MaskExportSession
from contexts.editing.application.geo_0704_export_de_mascara import (
    ExportedMask,
    export_mask_geotiff,
    export_mask_png,
    export_mask_preview,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAX_MASK_SIDE,
    Mask,
    MaskTooLargeError,
    PatchGrid,
)
from contexts.editing.domain.geo_0704_export_errors import (
    ExportTooLargeError,
    ExportWriteError,
    InvalidExportRequestError,
)

pytestmark = pytest.mark.geo
_MANIFEST = (
    Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0704/manifest.json"
)


@pytest.fixture
def spec() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    return data


@pytest.fixture
def sample(spec: dict[str, Any]) -> tuple[Mask, PatchGrid]:
    grid = PatchGrid(**spec["grid"])
    return Mask(grid.width, grid.height, bytes(map(int, "".join(spec["mask_rows"])))), grid


@pytest.fixture(autouse=True)
def process_temp_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))


def _decode_png(payload: bytes) -> tuple[int, int, bytes]:
    assert payload[:8] == b"\x89PNG\r\n\x1a\n"
    assert payload[12:16] == b"IHDR"
    offset = 8
    idat = bytearray()
    while offset < len(payload):
        length, kind = struct.unpack_from(">I4s", payload, offset)
        end = offset + 8 + length
        data = payload[offset + 8 : end]
        assert zlib.crc32(kind + data) == struct.unpack_from(">I", payload, end)[0]
        offset = end + 4
        if kind == b"IHDR":
            width, height, bits, color, compression, filtering, interlace = struct.unpack(
                ">IIBBBBB", data
            )
            assert (bits, color, compression, filtering, interlace) == (8, 0, 0, 0, 0)
        elif kind == b"IDAT":
            idat.extend(data)
        elif kind == b"IEND":
            assert offset == len(payload)
            break
    else:
        pytest.fail("missing IEND")
    scanlines = zlib.decompress(idat)
    stride = width + 1
    assert len(scanlines) == stride * height
    assert scanlines[::stride] == bytes(height)
    pixels = b"".join(scanlines[row + 1 : row + stride] for row in range(0, len(scanlines), stride))
    return width, height, pixels


def _assert_metadata(result: ExportedMask) -> bytes:
    payload = result.path.read_bytes()
    assert result.size_bytes == len(payload)
    assert result.sha256 == hashlib.sha256(payload).hexdigest()
    assert stat.S_IMODE(result.path.stat().st_mode) == 0o600
    assert stat.S_IMODE(result.path.parent.stat().st_mode) == 0o700
    return payload


def test_png_binary_pixels_crc_and_hash(sample: tuple[Mask, PatchGrid]) -> None:
    mask, _ = sample
    with MaskExportSession() as session:
        writer = StdlibMaskPngWriter(session)
        result = export_mask_png(mask, writer)
        assert result.format == "png"
        assert (result.width, result.height) == (mask.width, mask.height)
        assert result.crs is None
        assert result.transform is None
        expected = bytes(pixel * 255 for pixel in mask.data)
        assert _decode_png(_assert_metadata(result)) == (mask.width, mask.height, expected)
        repeat = export_mask_png(mask, writer)
        assert repeat.path != result.path
        assert _assert_metadata(repeat) == _assert_metadata(result)
        with pytest.raises(FrozenInstanceError):
            setattr(result, "width", 1)  # noqa: B010
    assert not result.path.parent.exists()


def test_geotiff_preserves_grid_and_mask(
    sample: tuple[Mask, PatchGrid], spec: dict[str, Any]
) -> None:
    mask, grid = sample
    with MaskExportSession() as session:
        result = export_mask_geotiff(mask, grid, RasterioMaskGeoTiffWriter(session))
        _assert_metadata(result)
        assert result.format == "geotiff"
        assert result.crs == grid.crs
        assert result.transform == grid.transform
        assert (result.width, result.height) == (grid.width, grid.height)
        with rasterio.open(result.path) as dataset:
            assert dataset.driver == "GTiff"
            assert (dataset.width, dataset.height, dataset.count) == (grid.width, grid.height, 1)
            assert dataset.crs.to_string() == grid.crs
            assert tuple(dataset.transform)[:6] == grid.transform
            assert tuple(dataset.bounds) == (380000, 7399988, 380010, 7400000)
            assert dataset.dtypes == ("uint8",)
            assert dataset.nodata == spec["geotiff_nodata"] == 255
            assert dataset.read(1).tobytes() == mask.data
        assert list(result.path.parent.iterdir()) == [result.path]


@pytest.mark.parametrize("transpose", [False, True])
def test_preview_preserves_thin_line(spec: dict[str, Any], transpose: bool) -> None:
    width, height = spec["preview"]["width"], spec["preview"]["height"]
    column = spec["preview"]["selected_column"]
    row = bytes(column) + b"\x01"
    if transpose:
        data = bytes(column * height) + b"\x01" * height
        width, height = height, width
    else:
        data = row * height
    with MaskExportSession() as session:
        result = export_mask_preview(Mask(width, height, data), StdlibMaskPngWriter(session))
        width, height, pixels = _decode_png(_assert_metadata(result))
        assert max(width, height) == 256
        expected = (
            bytes(width * (height - 1)) + b"\xff" * width
            if transpose
            else (bytes(width - 1) + b"\xff") * height
        )
        assert pixels == expected


def test_small_preview_is_full_resolution(sample: tuple[Mask, PatchGrid]) -> None:
    mask, _ = sample
    with MaskExportSession() as session:
        writer = StdlibMaskPngWriter(session)
        assert export_mask_preview(mask, writer).sha256 == export_mask_png(mask, writer).sha256


def test_maximum_export_dimensions() -> None:
    side = MAX_MASK_SIDE
    mask = Mask(side, side, bytes(side * side))
    with MaskExportSession() as session:
        result = export_mask_png(mask, StdlibMaskPngWriter(session))
        assert _decode_png(_assert_metadata(result)) == (side, side, mask.data)


@pytest.mark.parametrize("dimensions", [(4097, 1), (1, 4097)])
def test_oversize_rejected_before_io(dimensions: tuple[int, int], tmp_path: Path) -> None:
    width, height = dimensions
    with MaskExportSession() as session:
        writer = StdlibMaskPngWriter(session)
        mask = Mask(1, 1, b"\x00")
        with pytest.raises(MaskTooLargeError):
            Mask(width, height, bytes(width * height))
        # Exercise the export guard independently of the inherited Mask constructor.
        object.__setattr__(mask, "width", width)
        object.__setattr__(mask, "height", height)
        with pytest.raises(ExportTooLargeError):
            export_mask_preview(mask, writer)
        assert list(tmp_path.iterdir()) == []


def test_grid_mismatch_rejected_before_io(
    sample: tuple[Mask, PatchGrid], tmp_path: Path
) -> None:
    mask, grid = sample
    with MaskExportSession() as session:
        with pytest.raises(InvalidExportRequestError):
            export_mask_geotiff(
                Mask(1, 1, b"\x00"), grid, RasterioMaskGeoTiffWriter(session)
            )
        assert list(tmp_path.iterdir()) == []


def test_session_cleans_up_after_exception(sample: tuple[Mask, PatchGrid]) -> None:
    mask, grid = sample
    with pytest.raises(RuntimeError, match="interrupted"), MaskExportSession() as session:
        png = export_mask_png(mask, StdlibMaskPngWriter(session))
        tif = export_mask_geotiff(mask, grid, RasterioMaskGeoTiffWriter(session))
        assert png.path.parent == tif.path.parent
        raise RuntimeError("interrupted")
    assert not png.path.parent.exists()


def test_partial_write_is_removed_and_error_is_sanitized(
    sample: tuple[Mask, PatchGrid], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def fail(stream: BinaryIO, mask: Mask, header: bytes) -> None:
        stream.write(header)
        raise OSError(f"private path: {tmp_path}")

    monkeypatch.setattr(geo_0704_png, "_write_png", fail)
    with MaskExportSession() as session:
        with pytest.raises(ExportWriteError, match="^mask PNG export failed$") as caught:
            export_mask_png(sample[0], StdlibMaskPngWriter(session))
        assert caught.value.__cause__ is None
        assert caught.value.__suppress_context__
        assert len(list(tmp_path.iterdir())) == 1
        assert list(next(tmp_path.iterdir()).iterdir()) == []
    assert list(tmp_path.iterdir()) == []


def test_symlink_substitution_is_rejected(
    sample: tuple[Mask, PatchGrid], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    target = tmp_path / "existing.png"
    target.write_bytes(b"leave intact")
    write_png = geo_0704_png._write_png

    def substitute(stream: BinaryIO, mask: Mask, header: bytes) -> None:
        directory = next(tmp_path.glob("editing-mask-*"))
        path = next(directory.iterdir())
        path.unlink()
        path.symlink_to(target)
        write_png(stream, mask, header)

    monkeypatch.setattr(geo_0704_png, "_write_png", substitute)
    with MaskExportSession() as session, pytest.raises(ExportWriteError):
        export_mask_png(sample[0], StdlibMaskPngWriter(session))
    assert target.read_bytes() == b"leave intact"
    assert list(tmp_path.iterdir()) == [target]


def test_geo_readback_rejects_an_incorrect_affine(
    sample: tuple[Mask, PatchGrid], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    rasterio_open = rasterio.open

    def write_shifted(stream: BinaryIO, mode: str, **kwargs: Any) -> Any:
        if mode == "w":
            kwargs["transform"] @= rasterio.Affine.translation(1, 0)
        return rasterio_open(stream, mode, **kwargs)

    monkeypatch.setattr(rasterio, "open", write_shifted)
    with (
        MaskExportSession() as session,
        pytest.raises(ExportWriteError, match="^mask GeoTIFF export failed$"),
    ):
        export_mask_geotiff(*sample, RasterioMaskGeoTiffWriter(session))
    assert list(tmp_path.iterdir()) == []
