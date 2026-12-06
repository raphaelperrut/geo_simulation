import math
import struct
import tempfile
import warnings
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from rasterio.errors import NotGeoreferencedWarning  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]

from contexts.editing.application.geo_0704_export_de_mascara import (
    ExportedMask,
    MaskGeoTiffWriter,
    MaskPngWriter,
    export_mask_geotiff,
    export_mask_png,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    MAX_MASK_SIDE,
    BrushStroke,
    Mask,
    MaskTooLargeError,
    PatchGrid,
    PolygonSelection,
    RectangleSelection,
    SelectionOutsidePatchError,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import (
    AddSelection,
    Clear,
    EditPlan,
    Invert,
    MaskStep,
    RemoveSelection,
    Smooth,
)
from contexts.editing.domain.geo_0704_export_errors import ExportWriteError
from contexts.processing.application.geo_0901_job_service import ExecutionPhase
from contexts.raster.adapters.geo_0901_decodificador_de_tiles import RasterioTileDecoder
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0901_mosaico_do_cache import Mosaic, MosaicTileStore
from contexts.raster.domain.geo_0701_cache_aoi import InvalidAoiError, make_cache_key
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicIncompleteError,
    MosaicPolicyDeniedError,
)
from workers.pipeline import geo_0901_preparar_previa as pipeline
from workers.pipeline.geo_0901_payload_da_previa import PreviewRequest, parse_preview_payload
from workers.pipeline.geo_0901_preparar_previa import (
    EmptyPreviewMaskError,
    PreviewOutputs,
    prepare_preview,
)

TENANT = "tenant"
PROJECT = "018f0c57-0000-7000-8000-000000000001"
SOURCE = "source"
TEMPLATE = "https://tiles.invalid/{z}/{x}/{y}.png"
NOW = datetime(2026, 1, 1, tzinfo=UTC)
ZOOM = 2
X, Y = 500, 500
WIDTH, HEIGHT = 8, 6
ORIGIN = 20037508.342789244
RESOLUTION = 2 * ORIGIN / (256 << ZOOM)
BOUNDS = (
    -ORIGIN + X * RESOLUTION,
    ORIGIN - (Y + HEIGHT) * RESOLUTION,
    -ORIGIN + (X + WIDTH) * RESOLUTION,
    ORIGIN - Y * RESOLUTION,
)

pytestmark = [pytest.mark.unit, pytest.mark.geo]


class FixedClock:
    def now(self) -> datetime:
        return NOW


class Catalog:
    def __init__(self, denied: str | None = None) -> None:
        self.denied = denied
        self.calls: list[str] = []

    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **context: object
    ) -> str:
        assert provider_policy_id == "policy"
        assert at == NOW
        self.calls.append(capability)
        return "DENY" if capability == self.denied else "ALLOW"


class TileStore:
    def __init__(self, tile: bytes | None) -> None:
        self.tile = tile

    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        assert key == make_cache_key(
            TENANT, PROJECT, SOURCE, ZOOM, TileAddress(ZOOM, 1, 1), TEMPLATE
        )
        assert require_integrity
        return self.tile


class NoReads:
    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        pytest.fail("cache must not be read")


def _lonlat(x: float, y: float, zoom: int = ZOOM) -> tuple[float, float]:
    world = 256 << zoom
    return x * 360 / world - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / world))))


def _bbox(
    x0: float, y0: float, x1: float, y1: float, zoom: int = ZOOM
) -> tuple[float, float, float, float]:
    west, north = _lonlat(x0, y0, zoom)
    east, south = _lonlat(x1, y1, zoom)
    return west, south, east, north


def _point(col: float, row: float) -> tuple[float, float]:
    return _lonlat(X + col, Y + row)


def _rectangle(x0: float, y0: float, x1: float, y1: float) -> RectangleSelection:
    return RectangleSelection(_point(x0, y0), _point(x1, y1))


RECT = _rectangle(1.1, 1.1, 4.9, 3.9)
DEFAULT_STEPS = (AddSelection(RECT),)
BBOX = _bbox(X + 0.25, Y + 0.25, X + WIDTH - 0.25, Y + HEIGHT - 0.25)


def _request(steps: tuple[MaskStep, ...] = DEFAULT_STEPS) -> PreviewRequest:
    return PreviewRequest(TENANT, PROJECT, SOURCE, BBOX, ZOOM, EditPlan(steps))


def _prepare(
    store: MosaicTileStore,
    request: PreviewRequest | None = None,
    *,
    catalog: Catalog | None = None,
    owner_exceptions: frozenset[str] = frozenset(),
    checkpoint: Callable[[str], None] | None = None,
    phase: Callable[[ExecutionPhase], None] | None = None,
) -> PreviewOutputs:
    return prepare_preview(
        request if request is not None else _request(),
        cache_store=store,
        decoder=RasterioTileDecoder(),
        clock=FixedClock(),
        url_template=TEMPLATE,
        catalog=catalog if catalog is not None else Catalog(),
        provider_policy_id="policy",
        owner_exception_source_ids=owner_exceptions,
        checkpoint=checkpoint,
        phase=phase,
    )


@pytest.fixture
def tile() -> TileStore:
    pixels = np.empty((3, 256, 256), dtype=np.uint8)
    pixels[0] = np.arange(256, dtype=np.uint8)
    pixels[1] = np.arange(256, dtype=np.uint8)[:, None]
    pixels[2] = 120
    with MemoryFile() as memory, warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with memory.open(driver="PNG", width=256, height=256, count=3, dtype="uint8") as output:
            output.write(pixels)
        return TileStore(memory.read())


@pytest.fixture
def mask_temp_root(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    return tmp_path


def _png(data: bytes, *, bands: int, width: int, height: int) -> NDArray[np.uint8]:
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    assert struct.unpack_from(">IIBBBBB", data, 16) == (
        width,
        height,
        8,
        {1: 0, 3: 2}[bands],
        0,
        0,
        0,
    )
    with MemoryFile(data) as memory, warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with memory.open() as image:
            assert (image.width, image.height, image.count) == (width, height, bands)
            assert image.dtypes == ("uint8",) * bands
            pixels: NDArray[np.uint8] = image.read()
    return pixels


def test_outputs_bytes_grid_overlay_hashes_and_callbacks(
    tile: TileStore, mask_temp_root: Path
) -> None:
    events: list[str] = []
    payload = parse_preview_payload(
        {
            "cache_tenant": TENANT,
            "project_id": PROJECT,
            "source_id": SOURCE,
            "bbox": list(BBOX),
            "zoom": ZOOM,
            "edit_plan": {
                "steps": [
                    {
                        "operation": "add_selection",
                        "selection": {
                            "tipo": "retangulo",
                            "vertices": [list(RECT.corner_a), list(RECT.corner_b)],
                        },
                    },
                ]
            },
        }
    )
    catalog = Catalog()
    outputs = _prepare(
        tile, payload, catalog=catalog, checkpoint=events.append, phase=events.append
    )

    assert catalog.calls == ["can_view", "can_cache_temporarily"]
    assert events == [
        "PREPARING",
        "AFTER_MOSAIC",
        "EXECUTING",
        "AFTER_MASK",
        "COMPOSITING",
        "AFTER_OUTPUTS",
    ]
    assert not list(mask_temp_root.iterdir())
    assert (outputs.mosaic_width, outputs.mosaic_height) == (WIDTH, HEIGHT)
    assert (outputs.preview_width, outputs.preview_height) == (WIDTH, HEIGHT)
    assert max(outputs.preview_width, outputs.preview_height) <= MAX_MASK_SIDE

    for data, digest in (
        (outputs.mosaic_geotiff, outputs.mosaic_geotiff_sha256),
        (outputs.mask_png, outputs.mask_png_sha256),
        (outputs.mask_geotiff, outputs.mask_geotiff_sha256),
        (outputs.preview_png, outputs.preview_png_sha256),
    ):
        assert isinstance(data, bytes)
        assert sha256(data).hexdigest() == digest

    with (
        MemoryFile(outputs.mosaic_geotiff) as mosaic_file,
        MemoryFile(outputs.mask_geotiff) as mask_file,
        mosaic_file.open() as mosaic,
        mask_file.open() as mask,
    ):
        assert mosaic.crs.to_epsg() == mask.crs.to_epsg() == 3857
        assert tuple(mosaic.bounds) == pytest.approx(BOUNDS, rel=0, abs=1e-8)
        assert tuple(mask.bounds) == tuple(mosaic.bounds)
        assert tuple(mask.transform)[:6] == pytest.approx(
            (RESOLUTION, 0, BOUNDS[0], 0, -RESOLUTION, BOUNDS[3]), rel=0, abs=1e-8
        )
        assert mask.transform == mosaic.transform
        assert (mosaic.width, mosaic.height, mosaic.count) == (WIDTH, HEIGHT, 3)
        assert (mask.width, mask.height, mask.count) == (WIDTH, HEIGHT, 1)
        bits = mask.read(1)
        rgb = mosaic.read()

    expected = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    expected[1:4, 1:5] = 1
    np.testing.assert_array_equal(bits, expected)
    assert np.count_nonzero(bits) == outputs.mask_pixel_count == 12
    png_mask = _png(outputs.mask_png, bands=1, width=WIDTH, height=HEIGHT)[0]
    np.testing.assert_array_equal(png_mask, bits * 255)
    preview = _png(outputs.preview_png, bands=3, width=WIDTH, height=HEIGHT)
    assert tuple(rgb[:, 1, 1]) == (245, 245, 120)
    assert tuple(preview[:, 1, 1]) == (250, 122, 124)
    np.testing.assert_array_equal(preview[:, bits == 0], rgb[:, bits == 0])


@pytest.mark.parametrize(
    ("steps", "rows"),
    [
        pytest.param(
            (
                AddSelection(
                    PolygonSelection((_point(1.1, 1.1), _point(5.1, 1.1), _point(1.1, 5.2)))
                ),
            ),
            ("00000000", "01111000", "01110000", "01100000", "01000000", "00000000"),
            id="polygon",
        ),
        pytest.param(
            (AddSelection(BrushStroke((_point(3.7, 2.7),), 1)),),
            ("00000000", "00000000", "00011000", "00010000", "00000000", "00000000"),
            id="brush",
        ),
        pytest.param(
            (*DEFAULT_STEPS, RemoveSelection(_rectangle(2.1, 1.1, 3.9, 3.9))),
            ("00000000", "01001000", "01001000", "01001000", "00000000", "00000000"),
            id="add-remove",
        ),
        pytest.param(
            (AddSelection(_rectangle(2.1, 2.1, 4.9, 4.9)), Smooth(1)),
            ("00000000", "00000000", "00010000", "00111000", "00111000", "00010000"),
            id="smooth",
        ),
        pytest.param(
            (*DEFAULT_STEPS, Invert()),
            ("11111111", "10000111", "10000111", "10000111", "11111111", "11111111"),
            id="invert",
        ),
        pytest.param(
            (*DEFAULT_STEPS, Clear(), AddSelection(_rectangle(6.1, 4.1, 7.9, 5.9))),
            ("00000000", "00000000", "00000000", "00000000", "00000011", "00000011"),
            id="clear-add",
        ),
    ],
)
def test_edit_plans(tile: TileStore, steps: tuple[MaskStep, ...], rows: tuple[str, ...]) -> None:
    result = _prepare(tile, _request(steps))
    expected = np.array([list(row) for row in rows], dtype=np.uint8)
    np.testing.assert_array_equal(
        _png(result.mask_png, bands=1, width=WIDTH, height=HEIGHT)[0], expected * 255
    )
    assert result.mask_pixel_count == np.count_nonzero(expected)


def test_selection_outside_patch(tile: TileStore) -> None:
    request = _request((AddSelection(_rectangle(50, 50, 60, 60)),))
    with pytest.raises(SelectionOutsidePatchError):
        _prepare(tile, request)


def test_empty_mask_is_rejected_before_any_output(
    tile: TileStore, monkeypatch: pytest.MonkeyPatch, mask_temp_root: Path
) -> None:
    def unexpected_write(*args: object) -> None:
        pytest.fail("no output may be written for an empty mask")

    monkeypatch.setattr(pipeline, "write_mosaic_geotiff", unexpected_write)
    with pytest.raises(EmptyPreviewMaskError):
        _prepare(tile, _request((*DEFAULT_STEPS, Clear())))
    assert not list(mask_temp_root.iterdir())


@pytest.mark.parametrize(("width", "height"), [(MAX_MASK_SIDE + 1, 8), (8, MAX_MASK_SIDE + 1)])
def test_patch_size_is_checked_before_cache(
    width: int, height: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unexpected_mosaic(*args: object, **kwargs: object) -> None:
        pytest.fail("oversized windows must be rejected before the mosaic is built")

    monkeypatch.setattr(pipeline, "build_mosaic", unexpected_mosaic)
    bbox = _bbox(0.25, 0.25, width - 0.25, height - 0.25, zoom=5)
    with pytest.raises(MaskTooLargeError):
        _prepare(NoReads(), replace(_request(), bbox=bbox, zoom=5))


def test_geographic_bbox_is_validated_before_pixel_math() -> None:
    with pytest.raises(InvalidAoiError):
        _prepare(NoReads(), replace(_request(), bbox=(-1, -1, 1e308, 1)))


@pytest.mark.parametrize("capability", ["can_view", "can_cache_temporarily"])
def test_policy_denial_is_propagated(capability: str) -> None:
    with pytest.raises(MosaicPolicyDeniedError):
        _prepare(
            NoReads(), catalog=Catalog(denied=capability), owner_exceptions=frozenset({"other"})
        )


def test_owner_exception_is_forwarded(tile: TileStore) -> None:
    catalog = Catalog(denied="can_view")
    result = _prepare(tile, catalog=catalog, owner_exceptions=frozenset({SOURCE}))
    assert result.mask_pixel_count == 12
    assert catalog.calls == []


def test_missing_tile() -> None:
    with pytest.raises(MosaicIncompleteError):
        _prepare(TileStore(None))


def test_corrupted_tile() -> None:
    with pytest.raises(InvalidTileError):
        _prepare(TileStore(b"corrupt PNG"))


@pytest.mark.parametrize("stop", ["AFTER_MOSAIC", "AFTER_MASK", "AFTER_OUTPUTS", "COMPOSITING"])
def test_callback_exception_propagates_without_leftover_files(
    tile: TileStore, stop: str, mask_temp_root: Path
) -> None:
    cancelled = RuntimeError("cancelled")
    calls: list[str] = []

    def cancel(name: str) -> None:
        calls.append(name)
        if name == stop:
            assert not list(mask_temp_root.iterdir())
            raise cancelled

    with pytest.raises(RuntimeError) as caught:
        _prepare(tile, checkpoint=cancel, phase=cancel)
    assert caught.value is cancelled
    sequence = (
        "PREPARING",
        "AFTER_MOSAIC",
        "EXECUTING",
        "AFTER_MASK",
        "COMPOSITING",
        "AFTER_OUTPUTS",
    )
    assert calls == list(sequence[: sequence.index(stop) + 1])
    assert not list(mask_temp_root.iterdir())


@pytest.mark.parametrize("kind", ["png", "geotiff"])
def test_mask_hash_mismatch_cleans_session(
    tile: TileStore, kind: str, monkeypatch: pytest.MonkeyPatch, mask_temp_root: Path
) -> None:
    def corrupt(exported: ExportedMask) -> ExportedMask:
        content = exported.path.read_bytes()
        exported.path.write_bytes(content[:-1] + bytes([content[-1] ^ 1]))
        return exported

    if kind == "png":

        def bad_png(mask: Mask, writer: MaskPngWriter) -> ExportedMask:
            return corrupt(export_mask_png(mask, writer))

        monkeypatch.setattr(pipeline, "export_mask_png", bad_png)
    else:

        def bad_tiff(mask: Mask, grid: PatchGrid, writer: MaskGeoTiffWriter) -> ExportedMask:
            return corrupt(export_mask_geotiff(mask, grid, writer))

        monkeypatch.setattr(pipeline, "export_mask_geotiff", bad_tiff)

    with pytest.raises(ExportWriteError, match="integrity"):
        _prepare(tile)
    assert not list(mask_temp_root.iterdir())


def test_preview_downsamples_rgb_and_mask_at_the_same_pixel_centres() -> None:
    width = MAX_MASK_SIDE + 2
    rgb = bytearray(bytes((40, 80, 120)) * width)
    last_column = width - 1
    rgb[-3:] = bytes((100, 200, 240))
    mask = bytearray(width)
    mask[last_column] = 1
    mosaic = Mosaic(bytes(rgb), width, 1, 3, 0, BOUNDS, BBOX, ())
    # The encoder's defensive path is unreachable through the public patch size guard.
    data, out_width, out_height = pipeline._encode_preview(mosaic, bytes(mask))
    assert (out_width, out_height) == (MAX_MASK_SIDE, 1)
    output = _png(data, bands=3, width=out_width, height=out_height)
    np.testing.assert_array_equal(output[:, 0, 0], [40, 80, 120])
    np.testing.assert_array_equal(output[:, 0, -1], [177, 100, 184])
