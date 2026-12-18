"""GEO-2301: composite PNG export over synthetic cache tiles (offline, no disk)."""

import hashlib
import json
import struct
import zlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import numpy as np
import pytest

from apps.api.geo_2301_export_png_wiring import AoiExportPorts, CatalogExportPolicy
from contexts.catalog.domain.provider_policy import ProviderPolicy
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.processing.application.geo_1603_publicar_overlay_tiles import Tile
from contexts.processing.application.geo_2301_export_png_composto import (
    MAX_EXPORT_SIDE_PX,
    BaseSource,
    BaseUnavailableError,
    ExportLimitError,
    ExportNotAllowedError,
    ExportResult,
    GridPlan,
    InvalidExportRequestError,
    LayerRef,
    OverlayUnavailableError,
    Pixels,
    PolicyOutcome,
    alpha_composite,
    export_composite_png,
    sanitize_text,
    source_notice,
)
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    TILE_SIZE,
    TileAddress,
)
from contexts.raster.application.geo_0701_cache_aoi import plan_aoi_tiles
from contexts.raster.application.geo_0901_mosaico_do_cache import build_mosaic
from contexts.raster.domain.geo_0701_cache_aoi import AoiRequest, make_cache_key

pytestmark = [pytest.mark.unit, pytest.mark.geo]

MANIFEST = json.loads(Path("tests/fixtures/geo/geo-2301/manifest.json").read_text())
BBOX = tuple(MANIFEST["bbox"])
ZOOM = MANIFEST["zoom"]
TENANT, PROJECT, SOURCE = "tenant-a", str(UUID(int=7)), "geo-xyz"
TEMPLATE = "https://tiles.invalid/{z}/{x}/{y}.png"
NOW = datetime(2026, 12, 1, tzinfo=UTC)


class Clock:
    def now(self) -> datetime:
        return NOW


def base_tile(address: TileAddress) -> bytes:
    yy, xx = np.indices((TILE_SIZE, TILE_SIZE))
    red = (xx * MANIFEST["base"]["kx"] + address.x * 40) % 256
    green = (yy * MANIFEST["base"]["ky"] + address.y * 25) % 256
    blue = np.full_like(red, (address.x + 3 * address.y) * 10 % 256)
    return np.stack([red, green, blue], axis=2).astype(np.uint8).tobytes()


def overlay_tile(name: str) -> bytes:
    spec = MANIFEST["overlays"][name]
    tile = np.zeros((TILE_SIZE, TILE_SIZE, 4), dtype=np.uint8)
    x0, y0, x1, y1 = spec["rect"]
    tile[y0:y1, x0:x1] = spec["rgba"]
    return tile.tobytes()


class Cache:
    def __init__(self, tenant: str = TENANT, project: str = PROJECT) -> None:
        request = AoiRequest(tenant, project, SOURCE, BBOX, ZOOM)
        self.tiles = {
            make_cache_key(tenant, project, SOURCE, ZOOM, a, TEMPLATE): base_tile(a)
            for a in plan_aoi_tiles(request).tiles
        }
        self.reads: list[str] = []

    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        self.reads.append(key)
        return self.tiles.get(key)


class Decoder:
    def decode(self, content: bytes) -> bytes:
        return content  # the synthetic tile bytes are already raw RGB


class Overlays:
    """Published tile sets by overlay id; each tile is identified by its raw RGBA bytes."""

    def __init__(self, sets: dict[UUID, str], corrupt: bool = False) -> None:
        self.sets, self.corrupt, self.reads = sets, corrupt, 0

    def is_published(self, asset_id: UUID) -> bool:
        return asset_id in self.sets

    def lookup(self, asset_id: UUID, address: TileAddress) -> Tile | None:
        data = overlay_tile(self.sets[asset_id])
        if address.y != 3:  # the overlay only covers the northern tile
            return None
        return Tile(address.z, address.x, address.y, f"uri/{asset_id}", hash_of(data), len(data))

    def read(self, tile: Tile) -> bytes:
        self.reads += 1
        data = overlay_tile(self.sets[UUID(tile.storage_uri.split("/")[1])])
        return data[:-4] + b"\xff\xff\xff\xff" if self.corrupt else data


def hash_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source(**changes: object) -> BaseSource:
    values: dict[str, object] = dict(
        source_id=SOURCE,
        source_name=SOURCE,
        provider_policy_id="provider-policy.custom-tile-service",
        owner_exception=False,
        license_text_hash=None,
    )
    return BaseSource(**(values | changes))  # type: ignore[arg-type]


def make_ports(
    overlays: Overlays | None = None, cache: Cache | None = None, src: BaseSource | None = None
) -> tuple[AoiExportPorts, Cache]:
    cache = cache or Cache()
    ports = AoiExportPorts(
        tenant=TENANT,
        project=PROJECT,
        source=src or source(),
        url_template=TEMPLATE,
        store=cache,
        decoder=Decoder(),
        clock=Clock(),
        catalog=SourcePolicyCatalog.default(),
        overlays=overlays or Overlays({}),
        rgba=lambda content: content,
    )
    return ports, cache


class Allow:
    def decide(self, source: BaseSource) -> PolicyOutcome:
        return PolicyOutcome(True, "ALLOWED_BY_ATTESTATION", "v7")


class Deny:
    def decide(self, source: BaseSource) -> PolicyOutcome:
        return PolicyOutcome(False, "DENIED", "v7")


def parse_png(png: bytes) -> tuple[np.ndarray[Any, Any], dict[str, str]]:
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    pos, text, idat, size = 8, {}, b"", (0, 0)
    while pos < len(png):
        length, kind = struct.unpack(">I4s", png[pos : pos + 8])
        data = png[pos + 8 : pos + 8 + length]
        assert (
            zlib.crc32(kind + data) & 0xFFFFFFFF
            == struct.unpack(">I", png[pos + 8 + length : pos + 12 + length])[0]
        )
        if kind == b"IHDR":
            size = struct.unpack(">II", data[:8])
        elif kind == b"tEXt":
            key, _, value = data.partition(b"\x00")
            text[key.decode("latin-1")] = value.decode("latin-1")
        elif kind == b"IDAT":
            idat += data
        pos += 12 + length
    width, height = size
    rows = np.frombuffer(zlib.decompress(idat), dtype=np.uint8).reshape(height, 1 + width * 3)
    assert not rows[:, 0].any()
    return rows[:, 1:].reshape(height, width, 3), text


def run(
    ports: AoiExportPorts,
    layers: list[LayerRef] | None = None,
    policy: object | None = None,
    bbox: object = BBOX,
    zoom: int = ZOOM,
) -> ExportResult:
    return export_composite_png(
        project_id=PROJECT,
        bbox=bbox,  # type: ignore[arg-type]
        zoom=zoom,
        layers=layers or [],
        ports=ports,
        policy=policy or Allow(),  # type: ignore[arg-type]
    )


def mosaic_pixels() -> Pixels:
    cache = Cache()
    mosaic = build_mosaic(
        TENANT, PROJECT, SOURCE, BBOX, ZOOM, store=cache, decoder=Decoder(), clock=Clock(),
        url_template=TEMPLATE, catalog=SourcePolicyCatalog.default(),
        provider_policy_id="provider-policy.custom-tile-service",
        owner_exception_source_ids=frozenset({SOURCE}),
    )  # fmt: skip
    return np.frombuffer(mosaic.pixels, dtype=np.uint8).reshape(mosaic.height, mosaic.width, 3)


def test_fixture_tiles_match_manifest_hashes() -> None:
    for name, expected in MANIFEST["hashes"]["base_tiles"].items():
        z, x, y = map(int, name.split("/"))
        assert hash_of(base_tile(TileAddress(z, x, y))) == expected
    for name, expected in MANIFEST["hashes"]["overlays"].items():
        assert hash_of(overlay_tile(name)) == expected


def test_base_alone_is_the_cache_mosaic_in_the_bbox() -> None:
    ports, _ = make_ports()
    result = run(ports)
    image, _ = parse_png(result.png)
    expected = mosaic_pixels()
    assert expected.shape[:2] == tuple(MANIFEST["grid"])
    assert np.array_equal(image[: expected.shape[0]], expected)
    assert image.shape[0] > expected.shape[0]  # notice strip below the pixels


def overlay_layers() -> tuple[Overlays, list[LayerRef]]:
    a, b = uuid4(), uuid4()
    return Overlays({a: "red", b: "blue"}), [
        LayerRef("rev-top", 2, str(b)),
        LayerRef("rev-bottom", 1, str(a)),
    ]


def test_two_layers_in_order_top_wins() -> None:
    overlays, layers = overlay_layers()
    ports, _ = make_ports(overlays)
    image, text = parse_png(run(ports, layers).png)
    assert text["revision_ids"] == "rev-bottom,rev-top"
    probe = MANIFEST["probes"]
    red, overlap = probe["red_only"], probe["red_and_blue"]
    assert image[red["y"], red["x"]].tolist() == red["expected_rgb"]
    # inside the overlap the later (higher layer_order) layer decides the pixel
    assert image[overlap["y"], overlap["x"]].tolist() == overlap["expected_rgb"]
    assert image[probe["untouched"]["y"], probe["untouched"]["x"]].tolist() == (
        mosaic_pixels()[probe["untouched"]["y"], probe["untouched"]["x"]].tolist()
    )


def test_alpha_composite_arithmetic() -> None:
    base = np.full((1, 2, 3), 200, dtype=np.uint8)
    over = np.array([[[0, 0, 0, 0], [100, 0, 0, 51]]], dtype=np.uint8)
    out = alpha_composite(base, over)
    assert out[0, 0].tolist() == [200, 200, 200]
    assert out[0, 1].tolist() == [180, 160, 160]


def test_removed_layer_never_enters() -> None:
    overlays, layers = overlay_layers()
    ports, _ = make_ports(overlays)
    kept = [layer for layer in layers if layer.revision_id == "rev-bottom"]
    image, text = parse_png(run(ports, kept).png)
    assert text["revision_ids"] == "rev-bottom"
    assert "rev-top" not in text["revision_ids"]


def test_policy_denied_is_403_without_reading_any_tile() -> None:
    overlays, layers = overlay_layers()
    ports, cache = make_ports(overlays)
    with pytest.raises(ExportNotAllowedError) as caught:
        run(ports, layers, Deny())
    assert (caught.value.status, caught.value.code, caught.value.source_id) == (
        403,
        "EXPORT_NOT_ALLOWED_BY_SOURCE_POLICY",
        SOURCE,
    )
    assert cache.reads == [] and overlays.reads == 0


def test_default_catalog_denies_and_unknown_policy_is_fail_closed() -> None:
    catalog = SourcePolicyCatalog.default()
    policy = CatalogExportPolicy(catalog, Clock(), tenant=TENANT, project=PROJECT, principal_id="p")
    for policy_id in ("provider-policy.google-satellite", "nope", None):
        assert not policy.decide(source(provider_policy_id=policy_id)).allowed
    # the Owner exception comes from server configuration over a policy that declares it
    outcome = policy.decide(
        source(provider_policy_id="provider-policy.google-satellite", owner_exception=True)
    )
    assert (outcome.allowed, outcome.decision) == (True, "ALLOWED_BY_OWNER_EXCEPTION")
    assert not policy.decide(
        source(provider_policy_id="provider-policy.custom-tile-service", owner_exception=True)
    ).allowed


def test_catalog_allows_when_the_policy_grants_without_attestation() -> None:
    base = SourcePolicyCatalog.default().resolve("provider-policy.local-mosaic")
    assert base is not None
    granted = ProviderPolicy(
        **{
            **base.__dict__,
            "can_export_composite": True,
            "required_attestation": False,
            "attestation_gated_capabilities": None,
        }
    )
    catalog = SourcePolicyCatalog(
        ((next(iter(SourcePolicyCatalog.default().entries))[0], granted),)
    )
    policy = CatalogExportPolicy(catalog, Clock(), tenant=TENANT, project=PROJECT, principal_id="p")
    outcome = policy.decide(source(provider_policy_id="provider-policy.local-mosaic"))
    assert (outcome.allowed, outcome.decision, outcome.policy_version) == (
        True,
        "ALLOWED_BY_POLICY",
        "v1",
    )


def test_allowed_export_has_notice_strip_and_exact_metadata() -> None:
    overlays, layers = overlay_layers()
    ports, _ = make_ports(overlays)
    result = run(ports, layers)
    image, text = parse_png(result.png)
    notice = "Fonte: geo-xyz - uso sujeito aos termos da fonte"
    assert text == {
        "project_id": PROJECT,
        "revision_ids": "rev-bottom,rev-top",
        "source_id": SOURCE,
        "policy_version": "v7",
        "decision": "ALLOWED_BY_ATTESTATION",
        "source_notice": notice,
    }
    grid_h = MANIFEST["grid"][0]
    strip = image[grid_h:]
    assert strip[0, 0].tolist() == [24, 24, 24]
    assert (strip == 255).all(axis=2).any()  # drawn text
    assert result.metadata == text


def test_no_notice_when_base_is_not_external() -> None:
    ports, _ = make_ports(src=source(external=False))
    image, text = parse_png(run(ports).png)
    assert "source_notice" not in text and image.shape[:2] == tuple(MANIFEST["grid"])


def test_text_is_sanitized_for_text_chunks() -> None:
    assert sanitize_text("a\x00b\r\nc\x1b") == "a b c"
    assert "\x00" not in source_notice("evil\x00\r\nname")
    ports, _ = make_ports(src=source(source_name="x\x00\r\ny"))
    _, text = parse_png(run(ports).png)
    assert text["source_notice"] == "Fonte: x y - uso sujeito aos termos da fonte"


def test_hash_is_of_the_exact_bytes() -> None:
    ports, _ = make_ports()
    result = run(ports)
    assert result.sha256 == hashlib.sha256(result.png).hexdigest()


def test_tile_limit_is_422_on_the_calculated_grid() -> None:
    ports, cache = make_ports()
    with pytest.raises(ExportLimitError) as caught:
        run(ports, bbox=(-80.0, -40.0, -30.0, 10.0), zoom=12)
    assert caught.value.status == 422 and cache.reads == []


def test_pixel_limit_is_422_before_any_read() -> None:
    class Wide(AoiExportPorts):
        def plan(self, bbox: tuple[float, float, float, float], zoom: int) -> GridPlan:
            return GridPlan(10, MAX_EXPORT_SIDE_PX + 1, 256)

    ports, cache = make_ports()
    wide = Wide.__new__(Wide)
    wide.__dict__.update(ports.__dict__)
    with pytest.raises(ExportLimitError):
        run(wide)
    assert cache.reads == []


@pytest.mark.parametrize(
    ("bbox", "zoom"),
    [
        ((float("nan"), 0.0, 1.0, 1.0), 3),
        ((0.0, 0.0, float("inf"), 1.0), 3),
        ((1.0, 0.0, 0.0, 1.0), 3),
        ((0.0, 1.0, 1.0, 1.0), 3),
        ((0.0, 0.0, 1.0, 1.0), -1),
        ((0.0, 0.0, 1.0, 1.0), 31),
        ((0.0, 0.0, 1.0, 1.0), True),
        ((-181.0, 0.0, 1.0, 1.0), 3),
    ],
)
def test_invalid_bbox_or_zoom_is_422(bbox: tuple[float, ...], zoom: int) -> None:
    ports, cache = make_ports()
    with pytest.raises(InvalidExportRequestError):
        run(ports, bbox=bbox, zoom=zoom)
    assert cache.reads == []


def test_missing_overlay_is_409_never_partial() -> None:
    ports, _ = make_ports(Overlays({}))
    for layer in (LayerRef("r", 1, None), LayerRef("r", 1, str(uuid4())), LayerRef("r", 1, "x")):
        with pytest.raises(OverlayUnavailableError) as caught:
            run(ports, [layer])
        assert (caught.value.status, caught.value.code) == (409, "OVERLAY_UNAVAILABLE")


def test_corrupt_overlay_tile_is_409() -> None:
    asset = uuid4()
    ports, _ = make_ports(Overlays({asset: "red"}, corrupt=True))
    with pytest.raises(OverlayUnavailableError):
        run(ports, [LayerRef("r", 1, str(asset))])


def test_cache_keys_use_the_authenticated_scope_only() -> None:
    ports, cache = make_ports()
    run(ports)
    assert cache.reads and set(cache.reads) == set(cache.tiles)
    # tiles cached for another tenant are invisible: the export is incomplete, not partial
    ports, foreign = make_ports(cache=Cache(tenant="tenant-b"))
    with pytest.raises(BaseUnavailableError) as caught:
        run(ports)
    assert caught.value.status == 409 and not set(foreign.reads) & set(foreign.tiles)
