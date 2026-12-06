import hashlib
import io
import math
import warnings
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from rasterio.enums import Compression  # type: ignore[import-untyped]
from rasterio.errors import NotGeoreferencedWarning  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]
from rasterio.transform import from_origin  # type: ignore[import-untyped]

from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.raster.adapters.geo_0901_decodificador_de_tiles import RasterioTileDecoder
from contexts.raster.adapters.geo_0901_geotiff_do_mosaico import write_mosaic_geotiff
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_LATITUDE,
    ORIGIN_SHIFT_M,
    TileAddress,
)
from contexts.raster.application.geo_0901_mosaico_do_cache import Mosaic, TileDecoder, build_mosaic
from contexts.raster.domain.geo_0701_cache_aoi import InvalidAoiError, make_cache_key
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicIncompleteError,
    MosaicPolicyDeniedError,
    MosaicTooLargeError,
    MosaicWriteError,
)

pytestmark = [pytest.mark.unit, pytest.mark.geo]

TENANT, PROJECT, SOURCE = "tenant", "project", "source"
TEMPLATE = "https://tiles.invalid/{z}/{x}/{y}.png"
NOW = datetime(2026, 1, 1, tzinfo=UTC)


class FixedClock:
    def now(self) -> datetime:
        return NOW


class Catalog:
    def __init__(self, decisions: dict[str, str] | None = None) -> None:
        self.decisions = (
            {"can_view": "ALLOW", "can_cache_temporarily": "ALLOW"}
            if decisions is None
            else decisions
        )
        self.calls: list[str] = []

    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **kwargs: object
    ) -> str:
        assert provider_policy_id == "policy"
        assert at == NOW
        self.calls.append(capability)
        return self.decisions[capability]


class NoReads:
    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        pytest.fail("cache should not be read")


def _bbox(
    x0: float, y0: float, x1: float, y1: float, zoom: int = 2
) -> tuple[float, float, float, float]:
    world = 256 << zoom

    def latitude(row: float) -> float:
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * row / world))))

    return x0 * 360 / world - 180, latitude(y1), x1 * 360 / world - 180, latitude(y0)


def _encode(pixels: NDArray[np.uint8], driver: str = "PNG") -> bytes:
    height, width, bands = pixels.shape
    with MemoryFile() as memory, warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with memory.open(
            driver=driver, width=width, height=height, count=bands, dtype="uint8"
        ) as ds:
            ds.write(pixels.transpose(2, 0, 1))
        encoded: bytes = memory.read()
    return encoded


def _key(address: TileAddress) -> str:
    return make_cache_key(TENANT, PROJECT, SOURCE, address.z, address, TEMPLATE)


def _build(
    store: DiskTileCacheStore | NoReads,
    bbox: tuple[float, float, float, float],
    *,
    zoom: int = 2,
    catalog: Catalog | None = None,
    owner_exceptions: frozenset[str] = frozenset(),
    decoder: TileDecoder | None = None,
) -> Mosaic:
    return build_mosaic(
        TENANT,
        PROJECT,
        SOURCE,
        bbox,
        zoom,
        store=store,
        decoder=decoder or RasterioTileDecoder(),
        clock=FixedClock(),
        url_template=TEMPLATE + "?token=discarded",
        catalog=catalog or Catalog(),
        provider_policy_id="policy",
        owner_exception_source_ids=owner_exceptions,
    )


@pytest.fixture
def store(tmp_path: Path) -> DiskTileCacheStore:
    return DiskTileCacheStore(tmp_path, FixedClock())


@pytest.mark.parametrize(
    ("bbox_window", "pixel_window", "addresses"),
    [
        ((12, 47, 23, 51), (12, 47, 23, 51), (TileAddress(2, 0, 0),)),
        ((12, 47, 256, 256), (12, 47, 256, 256), (TileAddress(2, 0, 0),)),
        (
            (250.25, 251.25, 269.75, 270.75),
            (250, 251, 270, 271),
            tuple(TileAddress(2, x, y) for y in range(2) for x in range(2)),
        ),
    ],
)
def test_mosaic_crops_four_edges(
    store: DiskTileCacheStore,
    bbox_window: tuple[float, float, float, float],
    pixel_window: tuple[int, int, int, int],
    addresses: tuple[TileAddress, ...],
) -> None:
    rows, cols = np.indices((512, 512))
    rgb = np.stack((cols % 256, rows % 256, cols // 256 + 2 * (rows // 256)), axis=-1).astype(
        np.uint8
    )
    for address in addresses:
        x, y = address.x * 256, address.y * 256
        store.put_tile(_key(address), _encode(rgb[y : y + 256, x : x + 256]))

    catalog = Catalog()
    mosaic = _build(store, _bbox(*bbox_window), catalog=catalog)
    x0, y0, x1, y1 = pixel_window
    assert (mosaic.width, mosaic.height, mosaic.bands, mosaic.zoom) == (x1 - x0, y1 - y0, 3, 2)
    assert mosaic.tiles_used == addresses
    assert mosaic.pixels == rgb[y0:y1, x0:x1].tobytes()
    assert mosaic.bounds_lonlat == pytest.approx(_bbox(x0, y0, x1, y1))
    assert catalog.calls == ["can_view", "can_cache_temporarily"]


def test_missing_tiles_are_counted(store: DiskTileCacheStore) -> None:
    store.put_tile(_key(TileAddress(2, 0, 0)), _encode(np.zeros((256, 256, 3), dtype=np.uint8)))
    with pytest.raises(MosaicIncompleteError) as error:
        _build(store, _bbox(250, 250, 270, 270))
    assert error.value.missing_count == 3


@pytest.mark.parametrize(
    ("zoom", "message"),
    [(6, "tiles"), (5, "pixel budget")],
)
def test_limits_before_reading(zoom: int, message: str) -> None:
    with pytest.raises(MosaicTooLargeError, match=message):
        _build(NoReads(), (-180, -MAX_LATITUDE, 180, MAX_LATITUDE), zoom=zoom)


@pytest.mark.parametrize(
    ("bbox", "zoom"),
    [
        ((0, 0, math.inf, 10), 2),
        ((0, 0, 10**400, 10), 2),
        ((0, 0, 0, 10), 2),
        ((10, 0, 0, 10), 2),
        ((0, 0, 10, 0), 2),
        ((0, 0, 10, 10), 25),
    ],
)
def test_invalid_aoi_before_reading(bbox: tuple[float, float, float, float], zoom: int) -> None:
    with pytest.raises(InvalidAoiError):
        _build(NoReads(), bbox, zoom=zoom)


@pytest.mark.parametrize(
    "decisions",
    [
        {"can_view": "DENY", "can_cache_temporarily": "ALLOW"},
        {"can_view": "ALLOW", "can_cache_temporarily": "ATTESTATION_REQUIRED"},
        {"can_view": "ALLOW"},
    ],
)
def test_mosaic_policy_fails_closed(decisions: dict[str, str]) -> None:
    with pytest.raises(MosaicPolicyDeniedError):
        _build(
            NoReads(),
            _bbox(12, 47, 23, 51),
            catalog=Catalog(decisions),
            owner_exceptions=frozenset({"other-source"}),
        )


def test_exact_owner_exception_bypasses_catalog(store: DiskTileCacheStore) -> None:
    store.put_tile(_key(TileAddress(2, 0, 0)), _encode(np.zeros((256, 256, 3), dtype=np.uint8)))
    catalog = Catalog({})
    mosaic = _build(
        store, _bbox(12, 47, 23, 51), catalog=catalog, owner_exceptions=frozenset({SOURCE})
    )
    assert mosaic.pixels == bytes(11 * 4 * 3)
    assert not catalog.calls


@pytest.mark.parametrize("kind", ["corrupt", "unknown", "wrong_size", "wrong_dtype", "digest"])
def test_invalid_cached_tile(store: DiskTileCacheStore, tmp_path: Path, kind: str) -> None:
    key = _key(TileAddress(2, 0, 0))
    size = 128 if kind == "wrong_size" else 256
    if kind == "corrupt":
        encoded = b"\x89PNG\r\n\x1a\ncorrupt"
    elif kind == "unknown":
        encoded = b"GIF89a"
    elif kind == "wrong_dtype":
        with MemoryFile() as memory, warnings.catch_warnings():
            warnings.simplefilter("ignore", NotGeoreferencedWarning)
            with memory.open(driver="PNG", width=size, height=size, count=1, dtype="uint16") as ds:
                ds.write(np.zeros((size, size), dtype=np.uint16), 1)
            encoded = memory.read()
    else:
        encoded = _encode(np.zeros((size, size, 3), dtype=np.uint8))
    store.put_tile(key, encoded)
    if kind == "digest":
        digest = hashlib.sha256(key.encode()).hexdigest()
        entry = tmp_path / TENANT / "aoi-cache" / digest[:2] / digest[2:4] / digest
        entry.write_bytes(entry.read_bytes() + b"tampered")
    with pytest.raises(InvalidTileError) as error:
        _build(store, _bbox(12, 47, 23, 51))
    assert all(secret not in str(error.value) for secret in (key, TEMPLATE, str(tmp_path)))


def test_reject_invalid_decoder_output(store: DiskTileCacheStore) -> None:
    class ShortDecoder:
        def decode(self, content: bytes) -> bytes:
            return b"\x00\x01\x02"

    store.put_tile(_key(TileAddress(2, 0, 0)), b"encoded")
    with pytest.raises(InvalidTileError, match="RGB layout"):
        _build(store, _bbox(12, 47, 23, 51), decoder=ShortDecoder())


@pytest.mark.parametrize(("driver", "bands"), [("JPEG", 3), ("PNG", 4), ("PNG", 1)])
def test_decoder_returns_rgb(driver: str, bands: int) -> None:
    tile = np.full((256, 256, bands), 64, dtype=np.uint8)
    if bands == 4:
        tile[..., 3] = 0
    assert RasterioTileDecoder().decode(_encode(tile, driver)) == bytes([64]) * (256 * 256 * 3)


@pytest.mark.parametrize("file_output", [True, False])
def test_geotiff_roundtrip(store: DiskTileCacheStore, tmp_path: Path, file_output: bool) -> None:
    pixels = np.zeros((256, 256, 3), dtype=np.uint8)
    pixels[..., 0], pixels[..., 1], pixels[..., 2] = 10, 80, 190
    store.put_tile(_key(TileAddress(2, 0, 0)), _encode(pixels))
    mosaic = _build(store, _bbox(12, 47, 23, 51))
    path = tmp_path / "mosaic.tif"
    buffer = io.BytesIO()
    result = write_mosaic_geotiff(mosaic, path if file_output else buffer)
    encoded = path.read_bytes() if file_output else buffer.getvalue()
    assert result.sha256 == hashlib.sha256(encoded).hexdigest()
    assert result.size_bytes == len(encoded)
    resolution = 2 * ORIGIN_SHIFT_M / 1024
    expected = from_origin(
        -ORIGIN_SHIFT_M + 12 * resolution, ORIGIN_SHIFT_M - 47 * resolution, resolution, resolution
    )
    with MemoryFile(encoded) as memory, memory.open() as ds:
        assert ds.crs.to_epsg() == 3857
        assert ds.transform.almost_equals(expected)
        assert ds.compression == Compression.deflate
        assert (ds.width, ds.height, ds.count) == (11, 4, 3)
        assert ds.read().transpose(1, 2, 0).tobytes() == mosaic.pixels


def test_geotiff_failed_publish_preserves_file(
    store: DiskTileCacheStore, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_rename(src: str, dst: Path) -> None:
        raise OSError(f"cannot replace {dst}")

    store.put_tile(_key(TileAddress(2, 0, 0)), _encode(np.zeros((256, 256, 3), dtype=np.uint8)))
    mosaic = _build(store, _bbox(12, 47, 23, 51))
    destination = tmp_path / "mosaic.tif"
    destination.write_bytes(b"previous")
    monkeypatch.setattr("os.replace", fail_rename)
    with pytest.raises(MosaicWriteError) as error:
        write_mosaic_geotiff(mosaic, destination)
    assert str(destination) not in str(error.value)
    assert destination.read_bytes() == b"previous"
    assert not list(tmp_path.glob(".mosaic-*"))


def test_geotiff_failed_stream_write_discards_partial_bytes(store: DiskTileCacheStore) -> None:
    class ShortStream(io.BytesIO):
        def write(self, data: object) -> int:
            return super().write(b"partial")

    store.put_tile(_key(TileAddress(2, 0, 0)), _encode(np.zeros((256, 256, 3), dtype=np.uint8)))
    mosaic = _build(store, _bbox(12, 47, 23, 51))
    with ShortStream() as stream, pytest.raises(MosaicWriteError):
        try:
            write_mosaic_geotiff(mosaic, stream)
        finally:
            assert stream.getvalue() == b""
