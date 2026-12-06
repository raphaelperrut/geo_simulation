"""Prepare the internal preview artifacts from a validated request and cached tiles."""

import hashlib
import struct
import sys
import zlib
from collections.abc import Callable
from dataclasses import dataclass
from io import BytesIO

import numpy as np

from contexts.editing.adapters.geo_0704_geotiff import RasterioMaskGeoTiffWriter
from contexts.editing.adapters.geo_0704_png import StdlibMaskPngWriter
from contexts.editing.adapters.geo_0704_temp_session import MaskExportSession
from contexts.editing.application.geo_0703_editor_de_mascara import apply_plan
from contexts.editing.application.geo_0704_export_de_mascara import (
    ExportedMask,
    export_mask_geotiff,
    export_mask_png,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAX_MASK_SIDE,
    MaskTooLargeError,
    PatchGrid,
    SelectionError,
)
from contexts.editing.domain.geo_0704_export_errors import ExportWriteError
from contexts.processing.application.geo_0901_job_service import ExecutionPhase
from contexts.raster.adapters.geo_0901_geotiff_do_mosaico import write_mosaic_geotiff
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_LATITUDE,
    MAX_LONGITUDE,
    TILE_CRS,
)
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    SourcePolicyPort,
    _pixel_window,  # pyright: ignore[reportPrivateUsage]
)
from contexts.raster.application.geo_0701_cache_aoi import Clock
from contexts.raster.application.geo_0901_mosaico_do_cache import (
    MOSAIC_BANDS,
    Mosaic,
    MosaicTileStore,
    TileDecoder,
    build_mosaic,
)
from contexts.raster.domain.geo_0701_cache_aoi import InvalidAoiError
from contexts.raster.domain.geospatial_reference import MosaicWriteError
from workers.pipeline.geo_0901_payload_da_previa import PreviewRequest
from workers.pipeline.geo_0901_transformacao_mercator import WebMercatorTransform

# The overlay blends magenta RGB (255, 0, 128) at 50% opacity, rounding down.
_TINT_RGB = (255, 0, 128)
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class EmptyPreviewMaskError(SelectionError):
    """The edit plan left no selected pixels to preview."""


@dataclass(frozen=True, slots=True)
class PreviewOutputs:
    """Encoded artifacts: mosaic (patch), mask PNG (mask), mask GeoTIFF (output),
    and composited RGB PNG (overlay).
    """

    mosaic_geotiff: bytes
    mask_png: bytes
    mask_geotiff: bytes
    preview_png: bytes
    mosaic_geotiff_sha256: str
    mask_png_sha256: str
    mask_geotiff_sha256: str
    preview_png_sha256: str
    mosaic_width: int
    mosaic_height: int
    preview_width: int
    preview_height: int
    mask_pixel_count: int


def _check_window(request: PreviewRequest) -> None:
    west, south, east, north = request.bbox
    if (
        west < -MAX_LONGITUDE
        or east > MAX_LONGITUDE
        or south < -MAX_LATITUDE
        or north > MAX_LATITUDE
    ):
        raise InvalidAoiError("preview bbox is outside the Web Mercator domain")
    x0, y0, x1, y1 = _pixel_window(request.bbox, request.zoom)
    width, height = x1 - x0, y1 - y0
    if max(width, height) > MAX_MASK_SIDE or width * height * MOSAIC_BANDS > sys.maxsize:
        raise MaskTooLargeError(f"preview patch is limited to {MAX_MASK_SIDE}x{MAX_MASK_SIDE}")


def _read_mask(exported: ExportedMask) -> tuple[bytes, str]:
    try:
        content = exported.path.read_bytes()
    except OSError:
        raise ExportWriteError("temporary mask export could not be read") from None
    digest = hashlib.sha256(content).hexdigest()
    if digest != exported.sha256 or len(content) != exported.size_bytes:
        raise ExportWriteError("temporary mask export failed integrity verification")
    return content, digest


def _write_chunk(stream: BytesIO, kind: bytes, payload: bytes) -> None:
    stream.write(struct.pack(">I", len(payload)))
    stream.write(kind)
    stream.write(payload)
    stream.write(struct.pack(">I", zlib.crc32(payload, zlib.crc32(kind))))


def _encode_preview(mosaic: Mosaic, mask_data: bytes) -> tuple[bytes, int, int]:
    longest = max(mosaic.width, mosaic.height)
    scale = min(longest, MAX_MASK_SIDE)
    width = max(1, mosaic.width * scale // longest)
    height = max(1, mosaic.height * scale // longest)

    pixels = np.frombuffer(mosaic.pixels, dtype=np.uint8).reshape(
        mosaic.height, mosaic.width, MOSAIC_BANDS
    )
    selection = np.frombuffer(mask_data, dtype=np.uint8).reshape(mosaic.height, mosaic.width)
    tint = np.array(_TINT_RGB, dtype=np.uint16)
    # Map output pixel centres to the same nearest source pixels for imagery and mask.
    columns = (2 * np.arange(width) + 1) * mosaic.width // (2 * width)
    compressor = zlib.compressobj()
    with BytesIO() as stream:
        stream.write(_PNG_SIGNATURE)
        _write_chunk(stream, b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        for row in range(height):
            source_row = (2 * row + 1) * mosaic.height // (2 * height)
            rgb = pixels[source_row, columns]
            selected = selection[source_row, columns] != 0
            rgb[selected] = (rgb[selected] + tint) // 2
            compressed = compressor.compress(b"\x00" + rgb.tobytes())
            if compressed:
                _write_chunk(stream, b"IDAT", compressed)
        _write_chunk(stream, b"IDAT", compressor.flush())
        _write_chunk(stream, b"IEND", b"")
        return stream.getvalue(), width, height


def prepare_preview(
    request: PreviewRequest,
    *,
    cache_store: MosaicTileStore,
    decoder: TileDecoder,
    clock: Clock,
    url_template: str,
    catalog: SourcePolicyPort,
    provider_policy_id: str | None,
    owner_exception_source_ids: frozenset[str] = frozenset(),
    checkpoint: Callable[[str], None] | None = None,
    phase: Callable[[ExecutionPhase], None] | None = None,
) -> PreviewOutputs:
    """Compose cached imagery and an Editing mask, returning only encoded bytes."""
    _check_window(request)
    if phase is not None:
        phase("PREPARING")
    mosaic = build_mosaic(
        request.cache_tenant,
        request.project_id,
        request.source_id,
        request.bbox,
        request.zoom,
        store=cache_store,
        decoder=decoder,
        clock=clock,
        url_template=url_template,
        catalog=catalog,
        provider_policy_id=provider_policy_id,
        owner_exception_source_ids=owner_exception_source_ids,
    )
    if checkpoint is not None:
        checkpoint("AFTER_MOSAIC")
    if phase is not None:
        phase("EXECUTING")
    width, height = mosaic.width, mosaic.height
    west, south, east, north = mosaic.bounds_3857
    grid = PatchGrid(
        crs=TILE_CRS,
        transform=((east - west) / width, 0, west, 0, (south - north) / height, north),
        width=width,
        height=height,
    )
    mask = apply_plan(grid, request.edit_plan, WebMercatorTransform())
    count = mask.count
    if count == 0:
        raise EmptyPreviewMaskError("preview mask contains no selected pixels")
    if checkpoint is not None:
        checkpoint("AFTER_MASK")
    if phase is not None:
        phase("COMPOSITING")

    with BytesIO() as stream:
        written = write_mosaic_geotiff(mosaic, stream)
        mosaic_geotiff = stream.getvalue()
    mosaic_sha256 = hashlib.sha256(mosaic_geotiff).hexdigest()
    if mosaic_sha256 != written.sha256 or len(mosaic_geotiff) != written.size_bytes:
        raise MosaicWriteError("mosaic GeoTIFF failed integrity verification")

    with MaskExportSession() as session:
        mask_png, mask_png_sha256 = _read_mask(export_mask_png(mask, StdlibMaskPngWriter(session)))
        mask_geotiff, mask_geotiff_sha256 = _read_mask(
            export_mask_geotiff(mask, grid, RasterioMaskGeoTiffWriter(session))
        )
    preview_png, preview_width, preview_height = _encode_preview(mosaic, mask.data)
    del mosaic, mask
    preview_sha256 = hashlib.sha256(preview_png).hexdigest()
    if checkpoint is not None:
        checkpoint("AFTER_OUTPUTS")
    return PreviewOutputs(
        mosaic_geotiff=mosaic_geotiff,
        mask_png=mask_png,
        mask_geotiff=mask_geotiff,
        preview_png=preview_png,
        mosaic_geotiff_sha256=mosaic_sha256,
        mask_png_sha256=mask_png_sha256,
        mask_geotiff_sha256=mask_geotiff_sha256,
        preview_png_sha256=preview_sha256,
        mosaic_width=width,
        mosaic_height=height,
        preview_width=preview_width,
        preview_height=preview_height,
        mask_pixel_count=count,
    )
