"""GEO-0102 tests: 8 source kinds, CRS/transform/bounds/nodata, policy, ownership, isolation."""

import ast
import json
import math
import sqlite3
import struct
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest

from contexts.catalog.adapters.geo_0102_modelar_datasource_e_providerpolicy import (
    InMemoryCatalogRepository,
    parse_geotiff,
    parse_mbtiles,
    parse_wms_capabilities,
    parse_wmts_capabilities,
    tile_matrix_transform,
    tile_spec,
)
from contexts.catalog.application.geo_0102_modelar_datasource_e_providerpolicy import (
    CatalogService,
    CrossTenantAccessError,
    NotFoundError,
)
from contexts.catalog.domain.data_source import (
    KIND_CAPABILITIES,
    WEB_MERCATOR_HALF_WORLD,
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    InvalidGeoSpecError,
    InvalidIdentifierError,
    NoData,
    NoDataMode,
    PolicyViolationError,
    Scope,
    SourceKind,
    build_mosaic_spec,
)
from contexts.catalog.domain.provider_policy import CAPABILITIES, LicenseAttestation, ProviderPolicy

pytestmark = pytest.mark.geo

ROOT = Path(__file__).parents[3]
CONTRACT = (
    ROOT / "platform/geo-primitives/contracts/geo_0102_modelar_datasource_e_providerpolicy.json"
)
A = Scope("tenant-a", "org-a")
B = Scope("tenant-b", "org-b")
NOW = datetime(2026, 11, 28, tzinfo=UTC)
DS_ID = UUID("01900000-0000-7000-8000-000000000102")
TOL = 1e-9  # documented comparison tolerance (see domain REL_TOL / ABS_TOL)

# ------------------------------------------------------------------ synthetic fixtures


def make_tiff(
    *,
    width: int = 100,
    height: int = 50,
    epsg: int | None = 4326,
    scale: tuple[float, float] | None = (0.01, 0.01),
    tie: tuple[float, float] | None = (10.0, 20.0),
    nodata: bytes | None = b"-9999\x00",
    tiled: bool = False,
    overview: bool = False,
    big: bool = False,
) -> bytes:
    """Build a minimal real classic TIFF (IFD chain) carrying GeoTIFF tags."""
    end = ">" if big else "<"
    ifds: list[list[tuple[int, int, bytes]]] = []

    def ifd(sub: int, w: int, h: int, with_geo: bool) -> list[tuple[int, int, bytes]]:
        e: list[tuple[int, int, bytes]] = [
            (254, 4, struct.pack(end + "I", sub)),
            (256, 4, struct.pack(end + "I", w)),
            (257, 4, struct.pack(end + "I", h)),
        ]
        if tiled:
            e.append((322, 4, struct.pack(end + "I", 256)))
        if with_geo:
            if scale:
                e.append((33550, 12, struct.pack(end + "3d", scale[0], scale[1], 0.0)))
            if tie:
                e.append((33922, 12, struct.pack(end + "6d", 0, 0, 0, tie[0], tie[1], 0)))
            if epsg:
                key = 2048 if epsg == 4326 else 3072
                keys = (1, 1, 0, 2, 1025, 0, 1, 1, key, 0, 1, epsg)
                e.append((34735, 3, struct.pack(end + "12H", *keys)))
            if nodata is not None:
                e.append((42113, 2, nodata))
        return sorted(e, key=lambda t: t[0])

    ifds.append(ifd(0, width, height, True))
    if overview:
        ifds.append(ifd(1, width // 2, height // 2, False))
    out = bytearray(b"MM" if big else b"II")
    out += struct.pack(end + "HI", 42, 8)
    pos = 8
    blobs: list[bytes] = []
    layouts = []
    for entries in ifds:
        size = 2 + 12 * len(entries) + 4
        layouts.append((pos, size))
        pos += size
    ifd_bytes = bytearray()
    extra = bytearray()
    for n, entries in enumerate(ifds):
        start, size = layouts[n]
        ifd_bytes += struct.pack(end + "H", len(entries))
        for tag, typ, payload in entries:
            item = 1 if typ == 2 else {3: 2, 4: 4, 12: 8}[typ]
            count = len(payload) // item
            if len(payload) <= 4:
                ifd_bytes += struct.pack(end + "HHI", tag, typ, count) + payload.ljust(4, b"\0")
            else:
                ifd_bytes += struct.pack(end + "HHII", tag, typ, count, 0)
                blobs.append(payload)
                # patch offset after layout is known
                ifd_bytes[-4:] = struct.pack(end + "I", -1 & 0xFFFFFFFF)
        nxt = layouts[n + 1][0] if n + 1 < len(ifds) else 0
        ifd_bytes += struct.pack(end + "I", nxt)
    # second pass: assign offsets for out-of-line payloads in order
    data_start = pos
    cursor = data_start
    offsets = []
    for blob in blobs:
        offsets.append(cursor)
        extra += blob
        cursor += len(blob)
    marker = struct.pack(end + "I", 0xFFFFFFFF)
    for off in offsets:
        i = ifd_bytes.index(marker)
        ifd_bytes[i : i + 4] = struct.pack(end + "I", off)
    return bytes(out + ifd_bytes + extra)


def make_mbtiles(
    path: Path, bounds: str | None = "-46.7,-23.6,-46.6,-23.5", maxzoom: str = "12"
) -> Path:
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE metadata (name TEXT, value TEXT)")
        db.execute(
            "CREATE TABLE tiles (zoom_level INT, tile_column INT, tile_row INT, tile_data BLOB)"
        )
        db.execute("INSERT INTO metadata VALUES ('format','png')")
        if bounds is not None:
            db.execute("INSERT INTO metadata VALUES ('bounds', ?)", (bounds,))
        db.execute("INSERT INTO metadata VALUES ('maxzoom', ?)", (maxzoom,))
    return path


WMS_XML = """<WMS_Capabilities xmlns="http://www.opengis.net/wms" version="1.3.0"><Capability>
<Layer><EX_GeographicBoundingBox><westBoundLongitude>-46.7</westBoundLongitude>
<eastBoundLongitude>-46.5</eastBoundLongitude><southBoundLatitude>-23.7</southBoundLatitude>
<northBoundLatitude>-23.5</northBoundLatitude></EX_GeographicBoundingBox></Layer>
</Capability></WMS_Capabilities>"""

WMTS_XML = """<Capabilities xmlns="http://www.opengis.net/wmts/1.0"
 xmlns:ows="http://www.opengis.net/ows/1.1"><Contents>
<Layer><ows:WGS84BoundingBox><ows:LowerCorner>-46.7 -23.7</ows:LowerCorner>
<ows:UpperCorner>-46.5 -23.5</ows:UpperCorner></ows:WGS84BoundingBox></Layer>
<TileMatrixSet><ows:SupportedCRS>urn:ogc:def:crs:EPSG::3857</ows:SupportedCRS>
<TileMatrix><ows:Identifier>0</ows:Identifier><ScaleDenominator>559082264.0287178</ScaleDenominator>
<TopLeftCorner>-20037508.3427892 20037508.3427892</TopLeftCorner></TileMatrix>
<TileMatrix><ows:Identifier>3</ows:Identifier><ScaleDenominator>69885283.00358973</ScaleDenominator>
<TopLeftCorner>-20037508.3427892 20037508.3427892</TopLeftCorner></TileMatrix>
</TileMatrixSet></Contents></Capabilities>"""


def spec_for(kind: SourceKind, tmp_path: Path) -> GeoSpec:
    if kind is SourceKind.GOOGLE_SATELLITE or kind is SourceKind.XYZ:
        return tile_spec(10, (-46.7, -23.7, -46.5, -23.5))
    if kind is SourceKind.WMS:
        return parse_wms_capabilities(WMS_XML, 200, 200)
    if kind is SourceKind.WMTS:
        return parse_wmts_capabilities(WMTS_XML, "3")
    if kind is SourceKind.GEOTIFF:
        return parse_geotiff(make_tiff())[0]
    if kind is SourceKind.COG:
        return parse_geotiff(make_tiff(tiled=True, overview=True))[0]
    if kind is SourceKind.MBTILES:
        return parse_mbtiles(make_mbtiles(tmp_path / "t.mbtiles"))
    left = parse_geotiff(make_tiff())[0]
    right = parse_geotiff(make_tiff(tie=(11.0, 20.0)))[0]
    return build_mosaic_spec((left, right))


def source(kind: SourceKind, tmp_path: Path, scope: Scope = A, **kw: str) -> DataSource:
    return DataSource(
        scope=scope,
        source_id=kw.get("source_id", f"src-{kind.value.lower()}"),
        owner_principal_id=kw.get("owner", "principal-1"),
        kind=kind,
        location=f"opaque://{kind.value.lower()}",
        provider_policy_id="pol-1",
        spec=spec_for(kind, tmp_path),
        data_source_id=DS_ID,
        provider_id="provider",
    )


def policy(scope: Scope = A, **overrides: object) -> ProviderPolicy:
    """Canonical (FOUND-0032) policy granting every capability unless overridden."""
    fields: dict[str, object] = {
        "artifact_id": UUID("01900000-0000-7000-8000-000000000103"),
        "provider_policy_id": "pol-1",
        "provider_id": "provider",
        "policy_version": "1",
        "effective_from": NOW - timedelta(days=1),
        **dict.fromkeys(CAPABILITIES, True),
        "maximum_cache_ttl_seconds": 60,
        "required_attestation": False,
        "default_decision": "DENY",
        "tenant_id": scope.tenant_id,
    }
    return ProviderPolicy(**{**fields, **overrides})  # type: ignore[arg-type]


# ------------------------------------------------------- GEO_NUMERIC_FIXTURE: 8 kinds, values


@pytest.mark.parametrize("kind", list(SourceKind))
def test_every_kind_has_validated_crs_transform_bounds_nodata(
    kind: SourceKind, tmp_path: Path
) -> None:
    src = source(kind, tmp_path)
    spec = src.spec
    assert spec.epsg in (4326, 3857)
    assert isinstance(spec.transform, Affine) and isinstance(spec.bounds, Bounds)
    assert isinstance(spec.nodata, NoData)
    assert src.kind is kind


def test_geotiff_reference_values_with_tolerance(tmp_path: Path) -> None:
    spec, is_cog = parse_geotiff(make_tiff())
    assert not is_cog and spec.epsg == 4326
    t = spec.transform
    assert (t.a, t.b, t.c, t.d, t.e, t.f) == pytest.approx((0.01, 0, 10.0, 0, -0.01, 20.0), abs=TOL)
    b = spec.bounds
    assert (b.min_x, b.min_y, b.max_x, b.max_y) == pytest.approx((10.0, 19.5, 11.0, 20.0), abs=TOL)
    assert spec.nodata == NoData(NoDataMode.VALUE, -9999.0)


def test_cog_requires_tiling_and_overview() -> None:
    assert parse_geotiff(make_tiff(tiled=True, overview=True))[1] is True
    assert parse_geotiff(make_tiff(tiled=True))[1] is False
    assert parse_geotiff(make_tiff(overview=True))[1] is False


def test_big_endian_geotiff_and_projected_crs() -> None:
    spec, _ = parse_geotiff(
        make_tiff(big=True, epsg=3857, scale=(10.0, 10.0), tie=(-1000.0, 2000.0), nodata=b"nan\x00")
    )
    assert spec.epsg == 3857 and spec.nodata.mode is NoDataMode.NAN
    assert spec.bounds.max_x == pytest.approx(0.0, abs=1e-6)
    assert spec.bounds.min_y == pytest.approx(1500.0, abs=1e-6)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"epsg": None},
        {"scale": None},
        {"tie": None},
        {"nodata": None},
        {"nodata": b"abc\x00"},
        {"nodata": b"inf\x00"},
        {"epsg": 31983},
        {"width": 0},
        {"scale": (0.0, 0.01)},
        {"scale": (-0.01, 0.01)},
        {"tie": (1e308, 1e308)},
    ],
)
def test_geotiff_missing_or_invalid_geo_metadata_blocks(kwargs: dict[str, object]) -> None:
    with pytest.raises(InvalidGeoSpecError):
        parse_geotiff(make_tiff(**kwargs))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "data", [b"", b"II", b"XX\x2a\x00\x08\x00\x00\x00", b"II\x2b\x00\x08\x00\x00\x00"]
)
def test_non_tiff_rejected(data: bytes) -> None:
    with pytest.raises(InvalidGeoSpecError):
        parse_geotiff(data)


def test_truncated_tiff_rejected() -> None:
    with pytest.raises(InvalidGeoSpecError):
        parse_geotiff(make_tiff()[:40])


def test_mbtiles_parsed_from_real_sqlite(tmp_path: Path) -> None:
    spec = parse_mbtiles(make_mbtiles(tmp_path / "a.mbtiles"))
    assert spec.epsg == 3857 and spec.nodata.mode is NoDataMode.ALPHA
    res = 2 * WEB_MERCATOR_HALF_WORLD / (256 * 2**12)
    assert spec.transform.a == pytest.approx(res, rel=TOL)
    assert spec.bounds.min_x == pytest.approx(-5198620.22, abs=0.01)  # lon -46.7 in EPSG:3857


@pytest.mark.parametrize(
    "bounds, zoom",
    [(None, "5"), ("1,2,3", "5"), ("a,b,c,d", "5"), ("0,0,1,1", "x"), ("1,1,0,0", "5")],
)
def test_mbtiles_bad_metadata_blocks(tmp_path: Path, bounds: str | None, zoom: str) -> None:
    with pytest.raises(InvalidGeoSpecError):
        parse_mbtiles(make_mbtiles(tmp_path / "b.mbtiles", bounds, zoom))


def test_mbtiles_not_sqlite_blocks(tmp_path: Path) -> None:
    bad = tmp_path / "bad.mbtiles"
    bad.write_bytes(b"not a database")
    with pytest.raises(InvalidGeoSpecError):
        parse_mbtiles(bad)


def test_wms_mock_capabilities_reference_values() -> None:
    spec = parse_wms_capabilities(WMS_XML, 200, 200)
    assert spec.epsg == 4326 and spec.nodata.mode is NoDataMode.ALPHA
    assert spec.transform.a == pytest.approx(0.001, abs=TOL)
    assert spec.transform.e == pytest.approx(-0.001, abs=TOL)
    assert (spec.bounds.min_x, spec.bounds.max_y) == pytest.approx((-46.7, -23.5), abs=TOL)


def test_wms_invalid_inputs_block() -> None:
    with pytest.raises(InvalidGeoSpecError):
        parse_wms_capabilities(WMS_XML, 0, 10)
    with pytest.raises(InvalidGeoSpecError):
        parse_wms_capabilities("<WMS_Capabilities xmlns='http://www.opengis.net/wms'/>", 10, 10)


def test_wmts_mock_capabilities_reference_values() -> None:
    spec = parse_wmts_capabilities(WMTS_XML, "3")
    assert spec.transform.a == pytest.approx(tile_matrix_transform(3).a, rel=1e-9)
    assert spec.epsg == 3857 and spec.anchored_to_tile_matrix()
    with pytest.raises(InvalidGeoSpecError):
        parse_wmts_capabilities(WMTS_XML, "99")
    with pytest.raises(InvalidGeoSpecError):
        parse_wmts_capabilities(WMTS_XML.replace("3857", "4326"), "3")


@pytest.mark.parametrize("zoom", [0, 1, 19, 30])
def test_tile_matrix_zoom_limits(zoom: int) -> None:
    t = tile_matrix_transform(zoom)
    assert t.a == pytest.approx(156543.03392804097 / 2**zoom, rel=TOL)
    assert (t.c, t.f) == (-WEB_MERCATOR_HALF_WORLD, WEB_MERCATOR_HALF_WORLD)


@pytest.mark.parametrize("zoom", [-1, 31, 1.5, True, "3"])
def test_tile_matrix_invalid_zoom(zoom: object) -> None:
    with pytest.raises(InvalidGeoSpecError):
        tile_matrix_transform(zoom)  # type: ignore[arg-type]


def test_tile_kind_rejects_wrong_crs_matrix_or_nodata(tmp_path: Path) -> None:
    good = tile_spec(5, (-10, -10, 10, 10))
    for bad in (
        GeoSpec(4326, Affine(0.1, 0, -10, 0, -0.1, 10), Bounds(-10, -10, 10, 10), good.nodata),
        GeoSpec(3857, Affine(5.0, 0, 0, 0, -5.0, 0), good.bounds, good.nodata),
        GeoSpec(3857, good.transform, good.bounds, NoData(NoDataMode.VALUE, 0.0)),
    ):
        with pytest.raises(InvalidGeoSpecError):
            DataSource(A, "s", "p", SourceKind.XYZ, "loc", "pol-1", bad, DS_ID, "provider")


def test_raster_kinds_reject_alpha_and_wms_requires_alpha() -> None:
    spec = parse_geotiff(make_tiff())[0]
    alpha = GeoSpec(spec.epsg, spec.transform, spec.bounds, NoData(NoDataMode.ALPHA))
    with pytest.raises(InvalidGeoSpecError):
        DataSource(A, "s", "p", SourceKind.GEOTIFF, "loc", "pol-1", alpha, DS_ID, "provider")
    with pytest.raises(InvalidGeoSpecError):
        DataSource(A, "s", "p", SourceKind.WMS, "loc", "pol-1", spec, DS_ID, "provider")


def test_unanchored_transform_rejected() -> None:
    spec = parse_geotiff(make_tiff())[0]
    shifted = GeoSpec(4326, Affine(0.01, 0, 10.5, 0, -0.01, 20.0), spec.bounds, spec.nodata)
    with pytest.raises(InvalidGeoSpecError):
        DataSource(A, "s", "p", SourceKind.GEOTIFF, "loc", "pol-1", shifted, DS_ID, "provider")


@pytest.mark.parametrize(
    "bounds",
    [
        (0, 0, 0, 1),
        (1, 0, 0, 1),
        (0, 1, 1, 0),
        (math.nan, 0, 1, 1),
        (0, 0, math.inf, 1),
        (-181, 0, 1, 1),
        (0, -90.0000001, 1, 1),
        (0, 0, 180.0000001, 1),
        (True, 0, 1, 1),
    ],
)
def test_invalid_bounds_rejected(bounds: tuple[float, ...]) -> None:
    def build() -> GeoSpec:
        return GeoSpec(
            4326, Affine(0.1, 0, 0, 0, -0.1, 1), Bounds(*bounds), NoData(NoDataMode.ALPHA)
        )

    with pytest.raises(InvalidGeoSpecError):
        build()


def test_extent_edge_accepted() -> None:
    spec = GeoSpec(
        4326,
        Affine(1.0, 0, -180, 0, -1.0, 90),
        Bounds(-180, -90, 180, 90),
        NoData(NoDataMode.ALPHA),
    )
    assert spec.bounds.max_x == 180


@pytest.mark.parametrize(
    "args",
    [
        (0, 0, 0, 0, 0, 0),
        (1, 1, 0, 1, 1, 0),
        (math.nan, 0, 0, 0, -1, 0),
        (math.inf, 0, 0, 0, -1, 0),
        (1, 0, 0, 0, 1, 0),  # south-up unsupported
        (1, 0.5, 0, 0, -1, 0),  # rotated unsupported
        (5e-324 * 0, 0, 0, 0, -1, 0),
    ],
)
def test_invalid_transform_rejected(args: tuple[float, ...]) -> None:
    with pytest.raises(InvalidGeoSpecError):
        Affine(*args)


@pytest.mark.parametrize(
    "nodata",
    [
        (NoDataMode.VALUE, None),
        (NoDataMode.VALUE, math.nan),
        (NoDataMode.VALUE, math.inf),
        (NoDataMode.ALPHA, 0.0),
    ],
)
def test_invalid_nodata_rejected(nodata: tuple[NoDataMode, float | None]) -> None:
    with pytest.raises(InvalidGeoSpecError):
        NoData(*nodata)
    with pytest.raises(InvalidGeoSpecError):
        NoData("VALUE")  # type: ignore[arg-type]


def test_unsupported_epsg_and_missing_parts_rejected() -> None:
    t, b, n = Affine(1, 0, 0, 0, -1, 1), Bounds(0, 0, 1, 1), NoData(NoDataMode.NAN)
    with pytest.raises(InvalidGeoSpecError):
        GeoSpec(31983, t, b, n)
    with pytest.raises(InvalidGeoSpecError):
        GeoSpec(True, t, b, n)
    with pytest.raises(InvalidGeoSpecError):
        GeoSpec(4326, t, b, None)  # type: ignore[arg-type]
    with pytest.raises(InvalidGeoSpecError):
        GeoSpec(4326, None, b, n)  # type: ignore[arg-type]


# ----------------------------------------------------------------------------- local mosaic


def test_mosaic_union_bounds_with_reference_values() -> None:
    spec = spec_for(SourceKind.LOCAL_MOSAIC, Path("."))
    assert (spec.bounds.min_x, spec.bounds.max_x) == pytest.approx((10.0, 12.0), abs=TOL)
    assert (spec.bounds.min_y, spec.bounds.max_y) == pytest.approx((19.5, 20.0), abs=TOL)
    assert spec.transform.c == pytest.approx(10.0, abs=TOL)


def test_mosaic_rejects_empty_mixed_crs_pixel_size_and_nodata() -> None:
    base = parse_geotiff(make_tiff())[0]
    with pytest.raises(InvalidGeoSpecError):
        build_mosaic_spec(())
    for kw in (
        {"epsg": 3857, "scale": (0.01, 0.01), "tie": (10.0, 20.0)},
        {"scale": (0.02, 0.02)},
        {"nodata": b"0\x00"},
    ):
        with pytest.raises(InvalidGeoSpecError):
            build_mosaic_spec((base, parse_geotiff(make_tiff(**kw))[0]))


def test_mosaic_single_tile_equals_tile() -> None:
    base = parse_geotiff(make_tiff())[0]
    assert build_mosaic_spec((base,)) == base


# ------------------------------------------------------- ProviderPolicy / ownership (Phase A)


def test_policy_requires_explicit_flags_and_default_deny() -> None:
    with pytest.raises(ValueError):
        policy(can_view=1)
    with pytest.raises(ValueError):
        policy(default_decision="MAYBE")
    with pytest.raises(TypeError):
        ProviderPolicy(UUID(int=0))  # type: ignore[call-arg]
    bare = {k: v for k, v in policy().__dict__.items() if k != "default_decision"}
    assert ProviderPolicy(**bare).default_decision == "DENY"


@pytest.mark.parametrize("bad", ["", " ", None, 0, " x", "x "])
def test_no_implicit_owner_or_empty_ids(bad: object, tmp_path: Path) -> None:
    spec = spec_for(SourceKind.XYZ, tmp_path)
    with pytest.raises(InvalidIdentifierError):
        DataSource(A, "s", bad, SourceKind.XYZ, "l", "pol-1", spec, DS_ID, "provider")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        DataSource(A, bad, "p", SourceKind.XYZ, "l", "pol-1", spec, DS_ID, "provider")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Scope(bad, "o")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Scope("t", bad)  # type: ignore[arg-type]


def test_owner_principal_is_required_positional() -> None:
    with pytest.raises(TypeError):
        DataSource(A, "s", kind=SourceKind.XYZ)  # type: ignore[call-arg]


def service() -> tuple[CatalogService, InMemoryCatalogRepository]:
    repo = InMemoryCatalogRepository()
    return CatalogService(repo), repo


@pytest.mark.parametrize("kind", list(SourceKind))
def test_service_registers_every_kind_with_policy(kind: SourceKind, tmp_path: Path) -> None:
    svc, repo = service()
    svc.register_policy(A, policy())
    svc.register_source(A, source(kind, tmp_path), NOW)
    assert repo.get_source(A, f"src-{kind.value.lower()}").kind is kind


def test_policy_must_exist_and_permit_kind(tmp_path: Path) -> None:
    svc, _ = service()
    with pytest.raises(NotFoundError):
        svc.register_source(A, source(SourceKind.XYZ, tmp_path), NOW)
    svc.register_policy(A, policy(can_persist_source_pixels=False, can_create_derivative=False))
    with pytest.raises(PolicyViolationError):
        svc.register_source(A, source(SourceKind.GEOTIFF, tmp_path), NOW)
    with pytest.raises(PolicyViolationError):
        svc.register_source(A, source(SourceKind.LOCAL_MOSAIC, tmp_path), NOW)
    svc.register_source(A, source(SourceKind.XYZ, tmp_path), NOW)


def test_every_kind_has_a_permission_rule() -> None:
    assert set(KIND_CAPABILITIES) == set(SourceKind)
    assert all(set(caps) <= set(CAPABILITIES) for caps in KIND_CAPABILITIES.values())


def test_unknown_kind_is_denied_by_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    src = source(SourceKind.XYZ, tmp_path)
    monkeypatch.delitem(KIND_CAPABILITIES, SourceKind.XYZ)
    with pytest.raises(PolicyViolationError):
        src.check_policy(policy(), NOW)


def test_policy_tenant_mismatch_is_cross_tenant_and_binding_mismatch_is_violation(
    tmp_path: Path,
) -> None:
    src = source(SourceKind.XYZ, tmp_path)
    with pytest.raises(CrossTenantAccessError):
        src.check_policy(policy(scope=B), NOW)
    with pytest.raises(CrossTenantAccessError):
        src.check_policy(policy(tenant_id=None), NOW)
    with pytest.raises(PolicyViolationError):
        src.check_policy(policy(provider_policy_id="other"), NOW)
    with pytest.raises(PolicyViolationError):
        src.check_policy(policy(provider_id="other"), NOW)


def test_check_policy_is_fail_closed_on_validity_attestation_and_capability(
    tmp_path: Path,
) -> None:
    src = source(SourceKind.GOOGLE_SATELLITE, tmp_path)
    src.check_policy(policy(), NOW)
    with pytest.raises(PolicyViolationError):
        src.check_policy(policy(can_view=False), NOW)
    with pytest.raises(PolicyViolationError):  # expired
        src.check_policy(policy(effective_until=NOW), NOW)
    with pytest.raises(PolicyViolationError):  # not yet effective
        src.check_policy(policy(), NOW - timedelta(days=2))
    with pytest.raises(ValueError):  # naive time is rejected, never assumed
        src.check_policy(policy(), datetime(2026, 11, 28))  # noqa: DTZ001
    # default_decision ALLOW never grants a false capability
    with pytest.raises(PolicyViolationError):
        src.check_policy(policy(can_view=False, default_decision="ALLOW"), NOW)
    # attestation is a prerequisite and never a grant
    needs = policy(required_attestation=True)
    with pytest.raises(PolicyViolationError):
        src.check_policy(needs, NOW)
    src = replace(src, license_text_hash="a" * 64)
    att = LicenseAttestation(
        UUID("01900000-0000-7000-8000-000000000104"),
        "pol-1",
        "provider",
        "1",
        "owner",
        NOW - timedelta(hours=1),
        A.tenant_id,
        "project-1",
        src.source_id,
        "a" * 64,
    )
    src.check_policy(
        needs, NOW, att, authenticated_principal_id="owner", authorized_project_id="project-1"
    )
    for blocked in (replace(needs, can_view=False), replace(needs, policy_version="2")):
        with pytest.raises(PolicyViolationError):
            src.check_policy(
                blocked,
                NOW,
                att,
                authenticated_principal_id="owner",
                authorized_project_id="project-1",
            )
    assert policy().evaluate("unknown_capability", NOW) == "DENY"


def test_check_policy_requires_operation_capabilities_in_addition_to_kind(tmp_path: Path) -> None:
    src = source(SourceKind.GEOTIFF, tmp_path)
    edit = ("can_view", "can_use_for_inference", "can_create_derivative")
    blocked = policy(can_create_derivative=False)

    src.check_policy(blocked, NOW)
    with pytest.raises(PolicyViolationError) as caught:
        src.check_policy(blocked, NOW, operation_capabilities=edit)
    assert (caught.value.capability, caught.value.decision) == ("can_create_derivative", "DENY")

    with pytest.raises(PolicyViolationError) as caught:
        src.check_policy(policy(can_persist_source_pixels=False), NOW, operation_capabilities=edit)
    assert (caught.value.capability, caught.value.decision) == ("can_persist_source_pixels", "DENY")
    src.check_policy(policy(), NOW, operation_capabilities=edit)


def test_data_source_keeps_published_identity_invariants(tmp_path: Path) -> None:
    src = source(SourceKind.XYZ, tmp_path)
    assert src.tenant_id == A.tenant_id
    with pytest.raises(ValueError):
        replace(src, data_source_id=UUID(int=2))
    with pytest.raises(ValueError):
        replace(src, provider_id=" ")


def test_cross_tenant_read_and_write_denied(tmp_path: Path) -> None:
    svc, repo = service()
    svc.register_policy(A, policy())
    svc.register_source(A, source(SourceKind.XYZ, tmp_path), NOW)
    with pytest.raises(CrossTenantAccessError):
        repo.get_source(B, "src-xyz")
    with pytest.raises(CrossTenantAccessError):
        repo.get_policy(B, "pol-1")
    with pytest.raises(CrossTenantAccessError):
        svc.register_policy(B, policy(B))
    with pytest.raises(CrossTenantAccessError):
        repo.save_source(B, source(SourceKind.XYZ, tmp_path, A))
    with pytest.raises(CrossTenantAccessError):
        repo.save_policy(B, policy(A))
    with pytest.raises(CrossTenantAccessError):
        repo.get_source(Scope("tenant-b", "org-a"), "src-xyz")
    assert repo.get_source(A, "src-xyz").owner_principal_id == "principal-1"


def test_unknown_records_not_found() -> None:
    _, repo = service()
    with pytest.raises(NotFoundError):
        repo.get_source(A, "x")
    with pytest.raises(NotFoundError):
        repo.get_policy(A, "x")


def test_catalog_does_not_import_other_contexts() -> None:
    folder = ROOT / "contexts/catalog"
    modules = (
        "domain/data_source.py",
        "domain/provider_policy.py",
        "application/geo_0102_modelar_datasource_e_providerpolicy.py",
        "adapters/geo_0102_modelar_datasource_e_providerpolicy.py",
    )
    for module in modules:
        tree = ast.parse((folder / module).read_text())
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
            for name in names:
                assert not name.startswith("contexts.") or name.startswith("contexts.catalog")


def test_geo_numeric_fixture_contract_matches_domain() -> None:
    """GEO_NUMERIC_FIXTURE: the JSON contract mirrors the domain's numeric rules and kinds."""
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    assert set(contract["source_kinds"]) == {k.value for k in SourceKind}
    for kind, rules in contract["source_kinds"].items():
        assert set(rules["required_geo_fields"]) == {"epsg", "transform", "bounds", "nodata"}, kind
    tol = contract["tolerance"]
    assert tol["relative"] == 1e-9 and tol["absolute"] == {"4326": 1e-9, "3857": 1e-6}
    assert contract["tile_matrix"]["half_world_meters"] == WEB_MERCATOR_HALF_WORLD
    assert contract["tile_matrix"]["tile_size"] == 256
    assert contract["supported_epsg"] == {
        "4326": [-180.0, -90.0, 180.0, 90.0],
        "3857": [
            -WEB_MERCATOR_HALF_WORLD,
            -WEB_MERCATOR_HALF_WORLD,
            WEB_MERCATOR_HALF_WORLD,
            WEB_MERCATOR_HALF_WORLD,
        ],
    }
    assert contract["ownership"]["identity_writes_primary_aggregate"] is False
    assert contract["ownership"]["implicit_owner_allowed"] is False
