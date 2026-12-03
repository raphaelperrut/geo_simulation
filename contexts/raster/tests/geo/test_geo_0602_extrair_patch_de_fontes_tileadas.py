"""GEO-0602 acceptance: exact tile set, one fetch per tile, fail-closed, no partial mosaic."""

import json
import math
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.catalog.domain.provider_policy import CAPABILITIES, LicenseAttestation
from contexts.catalog.domain.source_policy_catalog import (
    SourcePolicyCatalog,
    SourcePolicyCategory,
)
from contexts.raster.application.geo_0508_pixel_budget_e_tamanho_adaptativo_de_patch import (
    MAX_PATCH_SAMPLES,
)
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    TileAddress,
    TileMatrixSet,
)
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    TilePatch,
    extract_tile_patch,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidTilePatchRoiError,
    TileAddressError,
    TileFetchError,
    TilePatchBudgetExceededError,
    TilePatchError,
    TilePatchPolicyDeniedError,
    UnexpectedTileFormatError,
)

pytestmark = pytest.mark.geo

MANIFEST = json.loads(
    (Path(__file__).parents[4] / "tests/fixtures/geo/geo-0602/manifest.json").read_text("utf-8")
)
BASE_CATALOG = SourcePolicyCatalog.default()
# Tenant-scoped copy (test data only): attestations are bound to a tenant, defaults have none.
CATALOG = SourcePolicyCatalog(
    tuple((c, replace(p, tenant_id="t1")) for c, p in BASE_CATALOG.entries)
)
POLICY = CATALOG.for_category(SourcePolicyCategory.LOCAL_MOSAIC)
assert POLICY is not None
POLICY_ID = POLICY.provider_policy_id
AT = datetime(2026, 12, 1, tzinfo=UTC)
LAT_MAX = 85.0511287798066


def make_ctx(policy_id: str) -> dict[str, object]:
    pol = CATALOG.resolve(policy_id)
    assert pol is not None
    att = LicenseAttestation(
        attestation_id=UUID("01930000-0000-7000-8000-000000009999"),
        provider_policy_id=pol.provider_policy_id,
        provider_id=pol.provider_id,
        policy_version=pol.policy_version,
        attested_by="u1",
        attested_at=datetime(2026, 11, 30, tzinfo=UTC),
        tenant_id="t1",
        project_id="p1",
        source_id="s1",
        text_hash="a" * 64,
        terms_id="terms",
        terms_version=1,
        accepted_capabilities=frozenset(CAPABILITIES),
    )
    return {
        "attestation": att,
        "authenticated_principal_id": "u1",
        "authorized_project_id": "p1",
        "source_id": "s1",
        "expected_text_hash": "a" * 64,
    }


CTX = make_ctx(POLICY_ID)


def value(x: int, y: int, band: int) -> int:
    return (7 * x + 13 * y + 31 * band) % 256


_UNSET = object()


class FakeSource:
    def __init__(self, bands: int = 3, fail_on: TileAddress | None = None, bad: object = _UNSET):
        self.bands = bands
        self.calls: list[TileAddress] = []
        self.fail_on = fail_on
        self.bad = bad

    def read_tile(self, address: TileAddress) -> bytes:
        self.calls.append(address)
        if address == self.fail_on:
            raise TileAddressError("secret internal detail")
        if self.bad is not _UNSET:
            return self.bad  # type: ignore[return-value]
        gx, gy = address.x * 256, address.y * 256
        return bytes(
            value(gx + c, gy + r, b)
            for r in range(256)
            for c in range(256)
            for b in range(self.bands)
        )


# Independent oracle (not the module's code): WebMercator global pixel from lon/lat.
def px(lon: float, z: int) -> float:
    return float((lon + 180.0) / 360.0 * 256 * 2**z)


def py(lat: float, z: int) -> float:
    s = math.sin(math.radians(lat))
    return float((0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * 256 * 2**z)


def run(source: Any, roi: Any, zoom: Any, margin: Any, bands: Any = 3, **kw: Any) -> TilePatch:
    return extract_tile_patch(
        source, roi, zoom, margin, bands=bands, catalog=CATALOG,
        provider_policy_id=POLICY_ID, at=AT, **{"decision_context": CTX, **kw},
    )  # fmt: skip


def check_content(p: TilePatch, left: int, top: int) -> None:
    for r in (0, p.height // 2, p.height - 1):
        for c in (0, p.width // 3, p.width - 1):
            for b in range(p.bands):
                got = p.pixels[(r * p.width + c) * p.bands + b]
                assert got == value(left + c, top + r, b)


def test_interior_exact_tiles_and_content() -> None:
    case = MANIFEST["cases"]["interior_z10"]
    w, s, e, n = case["roi"]
    z, m = case["zoom"], 5
    src = FakeSource()
    p = run(src, (w, s, e, n), z, m)
    x0, x1 = math.floor(px(w, z)), math.ceil(px(e, z))
    y0, y1 = math.floor(py(n, z)), math.ceil(py(s, z))
    assert (p.width, p.height) == (x1 - x0 + 2 * m, y1 - y0 + 2 * m)
    assert p.applied_margin == (m, m, m, m)
    expected = {
        TileAddress(z, tx, ty)
        for tx in range((x0 - m) // 256, (x1 + m - 1) // 256 + 1)
        for ty in range((y0 - m) // 256, (y1 + m - 1) // 256 + 1)
    }
    assert set(src.calls) == expected
    assert len(src.calls) == len(set(src.calls)) == len(p.tiles)
    assert len(p.pixels) == p.width * p.height * p.bands
    check_content(p, x0 - m, y0 - m)
    assert p.bounds_lonlat[0] < w < e < p.bounds_lonlat[2]
    assert p.bounds_lonlat[1] < s < n < p.bounds_lonlat[3]
    assert p.bounds_3857[0] < p.bounds_3857[2] and p.bounds_3857[1] < p.bounds_3857[3]
    with pytest.raises(AttributeError):
        p.width = 1  # type: ignore[misc]


def test_zero_margin() -> None:
    p = run(FakeSource(), (10.0, 10.0, 10.5, 10.5), 6, 0)
    assert p.applied_margin == (0, 0, 0, 0) and p.requested_margin == 0
    check_content(p, math.floor(px(10.0, 6)), math.floor(py(10.5, 6)))


def test_world_edges_clip_margin() -> None:
    case = MANIFEST["cases"]["world_corner_z2"]
    src = FakeSource(bands=4)
    p = run(src, tuple(case["roi"]), case["zoom"], 20, bands=4)
    assert p.applied_margin[0] == 0 and p.applied_margin[1] == 0
    assert p.applied_margin[2] == 20 and p.applied_margin[3] == 20
    assert p.bounds_lonlat[0] == -180.0
    assert abs(p.bounds_lonlat[3] - LAT_MAX) < 1e-9
    assert all(0 <= t.x < 4 and 0 <= t.y < 4 for t in src.calls)
    check_content(p, 0, 0)
    east = run(FakeSource(), (170.0, -10.0, 180.0, 0.0), 3, 7)
    assert east.applied_margin[2] == 0 and east.applied_margin[0] == 7
    south = run(FakeSource(), (0.0, -LAT_MAX, 1.0, -80.0), 3, 7)
    assert south.applied_margin[3] == 0 and south.applied_margin[1] == 7


def test_policy_denied_makes_zero_calls() -> None:
    src = FakeSource()
    for policy_id in ("provider-policy.unknown", None):
        with pytest.raises(TilePatchPolicyDeniedError):
            extract_tile_patch(
                src, (0.0, 0.0, 1.0, 1.0), 5, 0, bands=3, catalog=CATALOG,
                provider_policy_id=policy_id, at=AT,
            )  # fmt: skip
    with pytest.raises(TilePatchPolicyDeniedError):  # before the policy window opens
        extract_tile_patch(
            src, (0.0, 0.0, 1.0, 1.0), 5, 0, bands=3, catalog=CATALOG,
            provider_policy_id=POLICY_ID, at=datetime(2020, 1, 1, tzinfo=UTC),
        )  # fmt: skip
    with pytest.raises(TilePatchPolicyDeniedError):  # naive datetime: fail-closed
        extract_tile_patch(
            src, (0.0, 0.0, 1.0, 1.0), 5, 0, bands=3, catalog=CATALOG,
            provider_policy_id=POLICY_ID, at=datetime(2026, 12, 1),
        )  # fmt: skip
    assert src.calls == []


def test_missing_attestation_is_denied_with_zero_calls() -> None:
    src = FakeSource()
    google = CATALOG.for_category(SourcePolicyCategory.GOOGLE_SATELLITE)
    assert google is not None
    for category in SourcePolicyCategory:  # every category requires the attestation
        pol = CATALOG.for_category(category)
        assert pol is not None
        with pytest.raises(TilePatchPolicyDeniedError):
            extract_tile_patch(
                src, (0.0, 0.0, 1.0, 1.0), 5, 0, bands=3, catalog=CATALOG,
                provider_policy_id=pol.provider_policy_id, at=AT,
            )  # fmt: skip
    assert src.calls == []


def test_valid_attestation_allows_every_category() -> None:
    for category in SourcePolicyCategory:
        pol = CATALOG.for_category(category)
        assert pol is not None
        src = FakeSource()
        patch = extract_tile_patch(
            src, (0.0, 0.0, 1.0, 1.0), 5, 0, bands=3, catalog=CATALOG,
            provider_policy_id=pol.provider_policy_id, at=AT,
            decision_context=make_ctx(pol.provider_policy_id),
        )  # fmt: skip
        assert patch.tiles and len(src.calls) == len(patch.tiles)


def test_tile_failure_is_explicit_without_result() -> None:
    probe = FakeSource()
    full = run(probe, (10.0, 10.0, 12.0, 12.0), 8, 0)
    assert len(full.tiles) > 1
    target = full.tiles[len(full.tiles) // 2]
    src = FakeSource(fail_on=target)
    with pytest.raises(TileFetchError) as info:
        run(src, (10.0, 10.0, 12.0, 12.0), 8, 0)
    assert isinstance(info.value.__cause__, TileAddressError)
    assert "secret" not in str(info.value)
    assert len(src.calls) == len(set(src.calls))


@pytest.mark.parametrize(
    "bad",
    [b"", b"\x00" * (256 * 256 * 3 - 1), b"\x00" * (256 * 256 * 5), None, "x" * 196608],
)
def test_unexpected_tile_format(bad: object) -> None:
    src = FakeSource(bad=bad)
    with pytest.raises(UnexpectedTileFormatError):
        run(src, (10.0, 10.0, 10.0001, 10.0001), 8, 0)
    # 4 bands declared but 3-band tile returned
    with pytest.raises(UnexpectedTileFormatError):
        run(FakeSource(bands=3), (10.0, 10.0, 10.0001, 10.0001), 8, 0, bands=4)


def test_budget_counts_bands() -> None:
    # zoom 16, margin sized so pixels*3 fits but pixels*4 does not (checked before any fetch)
    roi = (10.0, 10.0, 10.0001, 10.0001)
    margin = 1100
    src4 = FakeSource(bands=4)
    w = math.ceil(px(10.0001, 16)) - math.floor(px(10.0, 16)) + 2 * margin
    h = math.ceil(py(10.0, 16)) - math.floor(py(10.0001, 16)) + 2 * margin
    assert w * h * 3 <= MAX_PATCH_SAMPLES < w * h * 4
    with pytest.raises(TilePatchBudgetExceededError):
        run(src4, roi, 16, margin, bands=4)
    assert src4.calls == []
    with pytest.raises(TilePatchBudgetExceededError):
        run(FakeSource(), (-50.0, -40.0, 50.0, 40.0), 12, 0)
    tiny = TileMatrixSet(0, 24, max_tiles=2)
    src = FakeSource()
    with pytest.raises(TilePatchBudgetExceededError):
        run(src, (10.0, 10.0, 12.0, 12.0), 8, 0, tms=tiny)
    assert src.calls == []


def test_antimeridian_and_polar_rejected() -> None:
    src = FakeSource()
    for roi in (
        (170.0, 0.0, -170.0, 10.0),
        (0.0, 0.0, 1.0, 85.06),
        (0.0, -86.0, 1.0, 0.0),
        (0.0, 5.0, 1.0, 0.0),
        (-181.0, 0.0, 0.0, 1.0),
        (0.0, 0.0, float("nan"), 1.0),
        (0.0, 0.0, 1.0),
    ):
        with pytest.raises(InvalidTilePatchRoiError):
            run(src, roi, 5, 0)
    for zoom, margin, bands in (
        (25, 0, 3),
        (-1, 0, 3),
        (5, -1, 3),
        (5, 0, 2),
        (5, 1.5, 3),
        (True, 0, 3),
    ):
        with pytest.raises(InvalidTilePatchRoiError):
            run(src, (0.0, 0.0, 1.0, 1.0), zoom, margin, bands=bands)
    with pytest.raises(InvalidTilePatchRoiError):
        run(src, (0.0, 0.0, 1.0, 1.0), 5, 0, tms=TileMatrixSet(6, 8))
    assert src.calls == []
    assert issubclass(InvalidTilePatchRoiError, TilePatchError)


def test_result_does_not_alias_source_buffer() -> None:
    shared = bytearray(256 * 256 * 3)

    class Aliasing:
        def read_tile(self, address: TileAddress) -> bytes:
            return shared  # type: ignore[return-value]

    p = run(Aliasing(), (10.0, 10.0, 10.0001, 10.0001), 8, 0)
    shared[:] = b"\xff" * len(shared)
    assert isinstance(p.pixels, bytes) and set(p.pixels) == {0}
