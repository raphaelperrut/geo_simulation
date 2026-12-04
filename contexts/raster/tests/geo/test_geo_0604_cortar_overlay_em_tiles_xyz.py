"""GEO-0604: overlay RGBA -> XYZ PNG tiles, omission of empty tiles, storage and manifest."""

import json
import math
import struct
import zlib
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.raster.application import geo_0604_cortar_overlay_em_tiles_xyz as tiling
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    TILE_SIZE,
    TileAddress,
    TileMatrixSet,
)
from contexts.raster.application.geo_0603_gerar_overlay_com_alpha import AlphaOverlay
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import (
    MAX_OVERLAY_PIXELS,
    OverlayScope,
    OverlayTileManifest,
    TileEntry,
    cut_overlay_tiles,
    encode_png_rgba,
    plan_overlay_tiles,
    publish_overlay_tiles,
    tile_idempotency_key,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidOverlayTileError,
    InvalidTilingOverlayError,
    OverlayTileConflictError,
    OverlayTileStorageUnavailableError,
    OverlayTilingError,
    OverlayTilingLimitExceededError,
    TileAddressError,
)

pytestmark = pytest.mark.geo

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = json.loads((ROOT / "tests/fixtures/geo/geo-0604/manifest.json").read_text("utf-8"))
TENANT = UUID("01900000-0000-7000-8000-000000000001")
PROJECT = UUID("01900000-0000-7000-8000-000000000002")
OVERLAY_ID = UUID("01900000-0000-7000-8000-000000000003")
SCOPE = OverlayScope(TENANT, "org", PROJECT)
_W, _H = 512, 256
EPSILON = Fraction(1, 10**6)  # tie rule of the fixture: east/south within 1e-6 pixel


def _bounds() -> tuple[float, float, float, float]:
    west = TileAddress(2, 1, 1).bounds_3857()
    east = TileAddress(2, 2, 1).bounds_3857()
    return (west[0], west[1], east[2], east[3])


def _overlay(half_transparent: bool = False) -> AlphaOverlay:
    out = bytearray()
    for r in range(_H):
        for c in range(_W):
            alpha = 0 if half_transparent and c >= 256 else (255 if (c + r) % 7 else 128)
            out += bytes((c % 256, r % 256, (c + r) % 256, alpha))
    return AlphaOverlay(_W, _H, 0, bytes(out))


def _decode_png(data: bytes) -> tuple[int, int, bytes]:
    """Independent decoder: checks signature, CRCs, IHDR and filter bytes."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, chunks = 8, []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind, body = data[pos + 4 : pos + 8], data[pos + 8 : pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length : pos + 12 + length])
        assert crc == zlib.crc32(kind + body)
        chunks.append((kind, body))
        pos += 12 + length
    assert [k for k, _ in chunks] == [b"IHDR", b"IDAT", b"IEND"]
    width, height, depth, colour, comp, filt, interlace = struct.unpack(">IIBBBBB", chunks[0][1])
    assert (depth, colour, comp, filt, interlace) == (8, 6, 0, 0, 0)
    limit = height * (1 + width * 4)
    inflater = zlib.decompressobj()
    raw = inflater.decompress(chunks[1][1], limit + 1)
    assert len(raw) == limit and not inflater.unconsumed_tail and inflater.eof
    rows = [raw[r * (1 + width * 4) : (r + 1) * (1 + width * 4)] for r in range(height)]
    assert all(row[0] == 0 for row in rows)
    return width, height, b"".join(row[1:] for row in rows)


def _axis(
    start: Fraction, step: Fraction, origin: Fraction, pixel: Fraction, size: int
) -> list[int]:
    out = []
    for i in range(TILE_SIZE):
        index = math.floor((start + (i + Fraction(1, 2)) * step - origin) / pixel + EPSILON)
        out.append(index if 0 <= index < size else -1)
    return out


def _oracle(overlay: AlphaOverlay, bounds: tuple[float, ...], tile: TileAddress) -> bytes:
    """Exact-rational nearest-neighbour oracle for one tile."""
    min_x, min_y, max_x, max_y = (Fraction(b) for b in bounds)
    t_min_x, _, t_max_x, t_max_y = (Fraction(b) for b in tile.bounds_3857())
    step = (t_max_x - t_min_x) / TILE_SIZE
    cols = _axis(t_min_x, step, min_x, (max_x - min_x) / overlay.width, overlay.width)
    rows = _axis(-t_max_y, step, -max_y, (max_y - min_y) / overlay.height, overlay.height)
    out = bytearray()
    for r in rows:
        for c in cols:
            if r < 0 or c < 0:
                out += bytes(4)
            else:
                o = (r * overlay.width + c) * 4
                out += overlay.rgba[o : o + 4]
    return bytes(out)


def _tile_set(pairs: list[tuple[TileAddress, bytes]]) -> set[tuple[int, int, int]]:
    return {(a.z, a.x, a.y) for a, _ in pairs}


def _expected(kind: str, zooms: range) -> set[tuple[int, int, int]]:
    return {tuple(t) for z in zooms for t in MANIFEST["expected_tiles"][kind][str(z)]}


class FakeStore:
    """Test double with the observable semantics of the object store adapter."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}
        self.by_idem: dict[str, tuple[str, str]] = {}
        self.calls: list[dict[str, Any]] = []
        self.fail: Exception | None = None

    def put_staged(self, tenant_id: UUID, data: bytes, **kwargs: Any) -> Any:
        if self.fail is not None:
            raise self.fail
        self.calls.append({"tenant_id": tenant_id, **kwargs})
        digest = sha256(data).hexdigest()
        key = kwargs["idempotency_key"]
        if key in self.by_idem:
            if self.by_idem[key][0] != digest:
                raise OverlayTileConflictError("idempotency key reused")
            return type("Staged", (), {"sha256": digest})()
        self.by_idem[key] = (digest, f"s3://bucket/{TENANT}/objects/{len(self.by_idem):032x}")
        self.objects[self.by_idem[key][1]] = data
        return type("Staged", (), {"sha256": digest})()

    def promote(self, staged: Any, *, expected_sha256: str) -> str:
        assert staged.sha256 == expected_sha256
        return next(uri for d, uri in self.by_idem.values() if d == expected_sha256)


class FakeIndex:
    def __init__(self) -> None:
        self.manifest: OverlayTileManifest | None = None
        self.saves = 0

    def save_manifest(self, scope: OverlayScope, manifest: OverlayTileManifest) -> None:
        self.manifest, self.saves = manifest, self.saves + 1

    def lookup(
        self, scope: OverlayScope, overlay_id: UUID, address: TileAddress
    ) -> TileEntry | None:
        if self.manifest is None or scope != SCOPE or overlay_id != self.manifest.overlay_id:
            return None
        return next((t for t in self.manifest.tiles if t.address == address), None)


def test_exact_tile_set_per_zoom_matches_fixture() -> None:
    cut = list(cut_overlay_tiles(_overlay(), _bounds(), TileMatrixSet(0, 3)))
    assert _tile_set(cut) == _expected("opaque", range(4))
    assert len(cut) == len(_tile_set(cut))
    assert {(a.z, a.x, a.y) for a in plan_overlay_tiles(_bounds(), TileMatrixSet(0, 3))} == (
        _expected("opaque", range(4))
    )


def test_png_pixels_match_exact_oracle_at_every_zoom() -> None:
    overlay = _overlay()
    for address, png in cut_overlay_tiles(overlay, _bounds(), TileMatrixSet(0, 3)):
        width, height, pixels = _decode_png(png)
        assert (width, height) == (TILE_SIZE, TILE_SIZE)
        assert pixels == _oracle(overlay, _bounds(), address)


def test_one_to_one_tiles_copy_overlay_pixels_exactly() -> None:
    overlay = _overlay()
    tiles = dict(cut_overlay_tiles(overlay, _bounds(), TileMatrixSet(2, 2)))
    for address, offset in ((TileAddress(2, 1, 1), 0), (TileAddress(2, 2, 1), 256)):
        _, _, pixels = _decode_png(tiles[address])
        for r in (0, 100, 255):
            start = (r * _W + offset) * 4
            assert pixels[r * 1024 : (r + 1) * 1024] == overlay.rgba[start : start + 1024]


def test_alpha_is_zero_outside_the_overlay_footprint() -> None:
    # 64x64 overlay inside the north-west quarter of z=3 tile (3, 4, 3).
    tile = TileAddress(3, 4, 3)
    t = tile.bounds_3857()
    quarter = (t[2] - t[0]) / 4
    bounds = (t[0] + quarter, t[3] - 2 * quarter, t[0] + 2 * quarter, t[3] - quarter)
    rgba = bytes((9, 8, 7, 255)) * (64 * 64)
    cut = dict(cut_overlay_tiles(AlphaOverlay(64, 64, 0, rgba), bounds, TileMatrixSet(3, 3)))
    assert set(cut) == {tile}
    _, _, pixels = _decode_png(cut[tile])
    alpha = pixels[3::4]
    for j in range(TILE_SIZE):
        for i in range(TILE_SIZE):
            inside = 64 <= i < 128 and 64 <= j < 128
            assert alpha[j * TILE_SIZE + i] == (255 if inside else 0)
    assert pixels == _oracle(AlphaOverlay(64, 64, 0, rgba), bounds, tile)


def test_empty_tiles_are_omitted() -> None:
    cut = list(cut_overlay_tiles(_overlay(True), _bounds(), TileMatrixSet(0, 3)))
    assert _tile_set(cut) == _expected("half_transparent", range(4))
    for _, png in cut:
        assert any(_decode_png(png)[2][3::4])


def test_fully_transparent_overlay_yields_no_tiles() -> None:
    clear = AlphaOverlay(_W, _H, 0, bytes(_W * _H * 4))
    assert list(cut_overlay_tiles(clear, _bounds(), TileMatrixSet(0, 3))) == []


def test_nearest_neighbour_upsampling_matches_oracle() -> None:
    tile = TileAddress(2, 1, 1)
    rgba = bytes(v for p in range(9) for v in (p * 20, 255 - p, p, 200))
    overlay = AlphaOverlay(3, 3, 0, rgba)
    ((address, png),) = list(cut_overlay_tiles(overlay, tile.bounds_3857(), TileMatrixSet(2, 2)))
    assert address == tile
    pixels = _decode_png(png)[2]
    assert pixels == _oracle(overlay, tile.bounds_3857(), tile)
    assert {pixels[o : o + 4] for o in range(0, len(pixels), 4)} == {
        rgba[o : o + 4] for o in range(0, 36, 4)
    }


def test_cut_is_deterministic() -> None:
    first = list(cut_overlay_tiles(_overlay(), _bounds(), TileMatrixSet(1, 2)))
    assert first == list(cut_overlay_tiles(_overlay(), _bounds(), TileMatrixSet(1, 2)))


def test_ceilings_are_below_gate_0603_and_fixture_agrees() -> None:
    ceilings = MANIFEST["ceilings"]
    assert MAX_OVERLAY_PIXELS == ceilings["max_overlay_pixels"] == 2048 * 2048
    assert ceilings["gate_0603_pixels"] > MAX_OVERLAY_PIXELS
    assert ceilings["max_overlay_tiles"] == tiling.MAX_OVERLAY_TILES


def test_pixel_ceiling_is_checked_before_the_buffer_is_touched() -> None:
    for width, height in ((2049, 1), (1, 2049), (2049, 2049), (10**9, 10**9)):
        with pytest.raises(OverlayTilingLimitExceededError):
            cut_overlay_tiles(AlphaOverlay(width, height, 0, b""), _bounds(), TileMatrixSet(2, 2))


def test_pixel_product_ceiling_applies(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tiling, "MAX_OVERLAY_PIXELS", 100)
    with pytest.raises(OverlayTilingLimitExceededError):
        cut_overlay_tiles(AlphaOverlay(11, 10, 0, b""), _bounds(), TileMatrixSet(2, 2))


def test_overlay_at_the_ceiling_is_accepted() -> None:
    size = tiling.MAX_OVERLAY_DIMENSION
    clear = AlphaOverlay(size, size, 0, bytes(size * size * 4))
    assert list(cut_overlay_tiles(clear, _bounds(), TileMatrixSet(2, 2))) == []


def test_tile_count_ceiling_uses_the_sum_over_zooms() -> None:
    world = (-20037508.0, -20037508.0, 20037508.0, 20037508.0)
    pixel = AlphaOverlay(1, 1, 0, bytes((1, 2, 3, 255)))
    with pytest.raises(OverlayTilingLimitExceededError):
        cut_overlay_tiles(pixel, world, TileMatrixSet(0, 6))
    with pytest.raises(OverlayTilingLimitExceededError):
        cut_overlay_tiles(pixel, world, TileMatrixSet(5, 5, max_tiles=10))
    assert len(plan_overlay_tiles(world, TileMatrixSet(0, 4))) == 1 + 4 + 16 + 64 + 256


@pytest.mark.parametrize(
    "overlay",
    [
        AlphaOverlay(2, 2, 0, bytes(15)),
        AlphaOverlay(2, 2, 0, bytes(17)),
        AlphaOverlay(0, 2, 0, b""),
        AlphaOverlay(-1, 2, 0, b""),
        AlphaOverlay(True, 2, 0, bytes(8)),
        AlphaOverlay(2, 2, 0, "x" * 16),  # type: ignore[arg-type]
    ],
)
def test_malformed_overlay_is_rejected(overlay: AlphaOverlay) -> None:
    with pytest.raises(OverlayTilingError):
        cut_overlay_tiles(overlay, _bounds(), TileMatrixSet(2, 2))


@pytest.mark.parametrize(
    "bounds",
    [
        (math.nan, 0.0, 1.0, 1.0),
        (0.0, 0.0, math.inf, 1.0),
        (1.0, 0.0, 1.0, 1.0),
        (0.0, 2.0, 1.0, 1.0),
        (-20037509.0, 0.0, 0.0, 1.0),
        (0.0, 0.0, 20037509.0, 1.0),
        (0.0, 0.0, 1.0),
        (0, 0, 1, True),
        "bounds",
    ],
)
def test_invalid_or_out_of_webmercator_bounds_are_rejected(bounds: Any) -> None:
    overlay = AlphaOverlay(1, 1, 0, bytes(4))
    with pytest.raises(InvalidTilingOverlayError):
        cut_overlay_tiles(overlay, bounds, TileMatrixSet(2, 2))


def test_png_encoder_adversarial_inputs_do_not_inflate() -> None:
    clear = encode_png_rgba(TILE_SIZE, TILE_SIZE, bytes(TILE_SIZE * TILE_SIZE * 4))
    assert len(clear) < 1024
    assert _decode_png(clear)[2] == bytes(TILE_SIZE * TILE_SIZE * 4)
    assert _decode_png(encode_png_rgba(1, 1, bytes((1, 2, 3, 4)))) == (1, 1, bytes((1, 2, 3, 4)))
    noise = bytes((i * 167 + (i >> 8) * 91 + 13) % 256 for i in range(TILE_SIZE * TILE_SIZE * 4))
    packed = encode_png_rgba(TILE_SIZE, TILE_SIZE, noise)
    assert len(packed) <= len(noise) + len(noise) // 100 + 200
    assert _decode_png(packed)[2] == noise


@pytest.mark.parametrize(
    ("width", "height", "size"),
    [
        (0, 1, 0),
        (1, 0, 0),
        (257, 1, 257 * 4),
        (1, 257, 257 * 4),
        (2, 2, 15),
        (2, 2, 17),
        (True, 1, 4),
    ],
)
def test_png_encoder_rejects_bad_dimensions(width: int, height: int, size: int) -> None:
    with pytest.raises(InvalidOverlayTileError):
        encode_png_rgba(width, height, bytes(size))


def test_publish_writes_tiles_with_fixed_media_type_and_opaque_keys() -> None:
    store, index = FakeStore(), FakeIndex()
    manifest = publish_overlay_tiles(
        store, index, SCOPE, OVERLAY_ID, _overlay(True), _bounds(), TileMatrixSet(0, 3)
    )
    expected = _expected("half_transparent", range(4))
    assert {(t.address.z, t.address.x, t.address.y) for t in manifest.tiles} == expected
    assert index.manifest == manifest and index.saves == 1
    assert manifest.omitted_empty == len(plan_overlay_tiles(_bounds(), TileMatrixSet(0, 3))) - len(
        expected
    )
    assert (manifest.width, manifest.height, manifest.bounds) == (_W, _H, _bounds())
    assert (manifest.min_zoom, manifest.max_zoom) == (0, 3)
    for entry in manifest.tiles:
        data = store.objects[entry.storage_uri]
        assert entry.sha256 == sha256(data).hexdigest() and entry.size_bytes == len(data)
        assert f"/{entry.address.z}/{entry.address.x}/{entry.address.y}" not in entry.storage_uri
    for call in store.calls:
        assert call["tenant_id"] == TENANT
        assert (call["declared_media_type"], call["classification"]) == ("image/png", "INTERNAL")
        assert call["idempotency_key"].startswith(f"overlay-tile:{OVERLAY_ID}:")
    assert len(store.calls) == len(expected)


def test_republishing_identical_tiles_is_idempotent() -> None:
    store, index = FakeStore(), FakeIndex()
    args = (SCOPE, OVERLAY_ID, _overlay(), _bounds(), TileMatrixSet(1, 2))
    first = publish_overlay_tiles(store, index, *args)
    writes = len(store.calls)
    assert publish_overlay_tiles(store, index, *args) == first
    assert len(store.calls) == writes


def test_different_content_for_a_published_tile_is_a_conflict() -> None:
    store, index = FakeStore(), FakeIndex()
    publish_overlay_tiles(
        store, index, SCOPE, OVERLAY_ID, _overlay(), _bounds(), TileMatrixSet(2, 2)
    )
    objects = dict(store.objects)
    changed = bytearray(_overlay().rgba)
    changed[0] ^= 0xFF
    with pytest.raises(OverlayTileConflictError):
        publish_overlay_tiles(
            store,
            index,
            SCOPE,
            OVERLAY_ID,
            AlphaOverlay(_W, _H, 0, bytes(changed)),
            _bounds(),
            TileMatrixSet(2, 2),
        )
    assert store.objects == objects


def test_store_level_key_conflict_is_reported() -> None:
    store = FakeStore()
    store.by_idem[tile_idempotency_key(OVERLAY_ID, TileAddress(2, 1, 1))] = ("0" * 64, "s3://b/x")
    with pytest.raises(OverlayTileConflictError):
        publish_overlay_tiles(
            store, FakeIndex(), SCOPE, OVERLAY_ID, _overlay(), _bounds(), TileMatrixSet(2, 2)
        )


def test_storage_unavailable_saves_no_manifest() -> None:
    store, index = FakeStore(), FakeIndex()
    store.fail = OverlayTileStorageUnavailableError("down")
    with pytest.raises(OverlayTileStorageUnavailableError):
        publish_overlay_tiles(
            store, index, SCOPE, OVERLAY_ID, _overlay(), _bounds(), TileMatrixSet(2, 2)
        )
    assert index.manifest is None and index.saves == 0


def test_idempotency_key_uses_canonical_integers() -> None:
    assert (
        tile_idempotency_key(OVERLAY_ID, TileAddress(3, 4, 2)) == f"overlay-tile:{OVERLAY_ID}:3/4/2"
    )
    with pytest.raises(TileAddressError):
        TileAddress(True, 0, 0)
