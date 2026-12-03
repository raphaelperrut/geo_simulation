"""GEO-0601 acceptance tests: TileAddress and TileMatrixSet (XYZ, EPSG:3857)."""

import json
import math
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_TILE_ZOOM,
    MAX_TILES_PER_REQUEST,
    TILE_SIZE,
    TileAddress,
    TileMatrixSet,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidTileBboxError,
    InvalidTileIndexError,
    InvalidTileZoomError,
    TileAddressError,
    TileCoordinateOutOfRangeError,
    TileLimitExceededError,
)

pytestmark = pytest.mark.geo

MANIFEST = json.loads(
    (Path(__file__).parents[4] / "tests/fixtures/geo/geo-0601/manifest.json").read_text()
)
TOL_M = MANIFEST["tolerance"]["metres"]
TOL_DEG = MANIFEST["tolerance"]["degrees"]
TOL_REL = MANIFEST["tolerance"]["resolution_relative"]
SHIFT = MANIFEST["origin_shift_m"]
MAX_LAT = MANIFEST["max_latitude"]


def test_manifest_matches_declared_constants() -> None:
    assert MANIFEST["issue_id"] == "GEO-0601"
    assert MANIFEST["files_on_disk"] == []
    assert MANIFEST["tile_size"] == TILE_SIZE == 256
    assert MANIFEST["max_tile_zoom"] == MAX_TILE_ZOOM
    assert MANIFEST["max_tiles_per_request"] == MAX_TILES_PER_REQUEST


def _mercator_fraction_y(lat: float) -> float:
    # Independent oracle: classic spherical Mercator with ln(tan(pi/4 + phi/2)).
    meters = 6378137.0 * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return float((SHIFT - meters) / (2 * SHIFT))


def test_z0_covers_the_world() -> None:
    tile = TileAddress(0, 0, 0)
    assert tile.bounds_3857() == pytest.approx((-SHIFT, -SHIFT, SHIFT, SHIFT), abs=TOL_M)
    assert tile.bounds_lonlat() == pytest.approx((-180.0, -MAX_LAT, 180.0, MAX_LAT), abs=TOL_DEG)


def test_z1_quadrants() -> None:
    assert TileAddress(1, 0, 0).bounds_lonlat() == pytest.approx(
        (-180.0, 0.0, 0.0, MAX_LAT), abs=TOL_DEG
    )
    assert TileAddress(1, 1, 0).bounds_lonlat() == pytest.approx(
        (0.0, 0.0, 180.0, MAX_LAT), abs=TOL_DEG
    )
    assert TileAddress(1, 0, 1).bounds_lonlat() == pytest.approx(
        (-180.0, -MAX_LAT, 0.0, 0.0), abs=TOL_DEG
    )
    assert TileAddress(1, 1, 1).bounds_3857() == pytest.approx((0.0, -SHIFT, SHIFT, 0.0), abs=TOL_M)


def test_z2_inner_latitude_literal() -> None:
    north = TileAddress(2, 0, 1).bounds_lonlat()[3]
    assert north == pytest.approx(MANIFEST["z2_row1_north_latitude"], abs=TOL_DEG)


def test_y_is_top_down() -> None:
    assert TileAddress(3, 0, 0).bounds_3857()[3] == pytest.approx(SHIFT, abs=TOL_M)
    assert TileAddress(3, 7, 7).bounds_3857()[1] == pytest.approx(-SHIFT, abs=TOL_M)


@pytest.mark.parametrize(
    ("lon", "lat", "expected"),
    [
        (-180.0, MAX_LAT, (1, 0, 0)),
        (180.0, MAX_LAT, (1, 1, 0)),
        (180.0, -MAX_LAT, (1, 1, 1)),
        (-180.0, -MAX_LAT, (1, 0, 1)),
        (0.0, 0.0, (1, 1, 1)),  # shared edge belongs to the east/south tile
        (-0.0001, 0.0001, (1, 0, 0)),  # west/north hemisphere
        (179.999999, 0.1, (1, 1, 0)),  # next to the antimeridian
        (-179.999999, -0.1, (1, 0, 1)),
        (0.0, MAX_LAT, (1, 1, 0)),  # northern pole limit
        (0.0, -MAX_LAT, (1, 1, 1)),  # southern pole limit
    ],
)
def test_tile_for_lonlat_edges(lon: float, lat: float, expected: tuple[int, int, int]) -> None:
    assert TileAddress.from_lonlat(lon, lat, expected[0]) == TileAddress(*expected)


def test_tile_for_lonlat_rio_z10_matches_independent_oracle() -> None:
    lon, lat, z = -43.2, -22.9, 10
    tile = TileAddress.from_lonlat(lon, lat, z)
    assert tile.x == math.floor((lon + 180) / 360 * 2**z) == 389
    assert tile.y == math.floor(_mercator_fraction_y(lat) * 2**z)


@pytest.mark.parametrize(
    ("lon", "lat", "z"),
    [(-43.2, -22.9, 10), (151.2, -33.9, 14), (-179.9, 80.0, 6), (179.9, -80.0, 20), (0.5, 0.5, 0)],
)
def test_round_trip_coordinate_tile_bbox(lon: float, lat: float, z: int) -> None:
    west, south, east, north = TileAddress.from_lonlat(lon, lat, z).bounds_lonlat()
    assert west - TOL_DEG <= lon <= east + TOL_DEG
    assert south - TOL_DEG <= lat <= north + TOL_DEG


def test_bounds_3857_and_lonlat_are_consistent() -> None:
    tile = TileAddress(5, 11, 13)
    min_x, min_y, max_x, max_y = tile.bounds_3857()
    west, south, east, north = tile.bounds_lonlat()
    assert west == pytest.approx(math.degrees(min_x / 6378137.0), abs=TOL_DEG)
    assert east == pytest.approx(math.degrees(max_x / 6378137.0), abs=TOL_DEG)
    # Independent inverse Mercator via the Gudermannian form 2*atan(exp(y/R)) - pi/2.
    for meters, deg in ((min_y, south), (max_y, north)):
        assert deg == pytest.approx(
            math.degrees(2 * math.atan(math.exp(meters / 6378137.0)) - math.pi / 2), abs=TOL_DEG
        )


def test_parent_and_children() -> None:
    tile = TileAddress(3, 5, 2)
    assert tile.parent() == TileAddress(2, 2, 1)
    assert tile.children() == (
        TileAddress(4, 10, 4),
        TileAddress(4, 11, 4),
        TileAddress(4, 10, 5),
        TileAddress(4, 11, 5),
    )
    assert all(child.parent() == tile for child in tile.children())
    west, south, east, north = tile.bounds_3857()
    kids = [c.bounds_3857() for c in tile.children()]
    assert min(k[0] for k in kids) == pytest.approx(west, abs=TOL_M)
    assert max(k[2] for k in kids) == pytest.approx(east, abs=TOL_M)
    assert min(k[1] for k in kids) == pytest.approx(south, abs=TOL_M)
    assert max(k[3] for k in kids) == pytest.approx(north, abs=TOL_M)


def test_tile_address_is_immutable() -> None:
    tile = TileAddress(1, 0, 0)
    with pytest.raises(FrozenInstanceError):
        tile.z = 2  # type: ignore[misc]


@pytest.mark.parametrize("z", [-1, MAX_TILE_ZOOM + 1, 1.0, True, "1", None])
def test_invalid_zoom(z: object) -> None:
    with pytest.raises(InvalidTileZoomError):
        TileAddress(z, 0, 0)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("z", "x", "y"),
    [(0, 1, 0), (0, 0, 1), (1, 2, 0), (1, 0, 2), (3, -1, 0), (3, 0, -1), (2, 0.0, 0), (2, 0, True)],
)
def test_invalid_index(z: int, x: object, y: object) -> None:
    with pytest.raises(InvalidTileIndexError):
        TileAddress(z, x, y)  # type: ignore[arg-type]


def test_max_zoom_is_valid_and_edges_exist() -> None:
    n = 2**MAX_TILE_ZOOM
    assert TileAddress(MAX_TILE_ZOOM, n - 1, n - 1).bounds_3857()[2] == pytest.approx(
        SHIFT, abs=TOL_M
    )
    with pytest.raises(InvalidTileIndexError):
        TileAddress(MAX_TILE_ZOOM, n, 0)
    with pytest.raises(InvalidTileZoomError):
        TileAddress(MAX_TILE_ZOOM, 0, 0).children()
    with pytest.raises(InvalidTileZoomError):
        TileAddress(0, 0, 0).parent()


@pytest.mark.parametrize(
    ("lon", "lat"),
    [
        (0.0, 85.06),
        (0.0, -85.06),
        (0.0, 90.0),
        (180.0001, 0.0),
        (-180.0001, 0.0),
        (math.nan, 0.0),
        (0.0, math.inf),
        ("0", 0.0),
    ],
)
def test_lonlat_outside_webmercator_raises_without_clamp(lon: object, lat: object) -> None:
    with pytest.raises(TileCoordinateOutOfRangeError):
        TileAddress.from_lonlat(lon, lat, 5)  # type: ignore[arg-type]


def test_domain_errors_share_a_family() -> None:
    for error in (
        InvalidTileZoomError,
        InvalidTileIndexError,
        TileCoordinateOutOfRangeError,
        InvalidTileBboxError,
        TileLimitExceededError,
    ):
        assert issubclass(error, TileAddressError)


def test_matrix_resolution_per_level() -> None:
    matrix = TileMatrixSet(0, 10)
    assert matrix.resolution(0) == pytest.approx(MANIFEST["resolution_z0_m_per_px"], rel=TOL_REL)
    assert matrix.resolution(10) == pytest.approx(MANIFEST["resolution_z10_m_per_px"], rel=TOL_REL)
    assert list(matrix.zoom_levels()) == list(range(11))
    # Independent: halves at each level, and tile span / 256 px.
    for z in range(1, 11):
        assert matrix.resolution(z) == pytest.approx(matrix.resolution(z - 1) / 2, rel=TOL_REL)
        width = TileAddress(z, 0, 0).bounds_3857()
        assert (width[2] - width[0]) / TILE_SIZE == pytest.approx(matrix.resolution(z), rel=1e-9)


@pytest.mark.parametrize(("lo", "hi"), [(-1, 3), (3, 2), (0, MAX_TILE_ZOOM + 1), (0.0, 2)])
def test_matrix_invalid_range(lo: object, hi: object) -> None:
    with pytest.raises(InvalidTileZoomError):
        TileMatrixSet(lo, hi)  # type: ignore[arg-type]


def test_matrix_resolution_outside_range() -> None:
    with pytest.raises(InvalidTileZoomError):
        TileMatrixSet(2, 4).resolution(1)
    with pytest.raises(InvalidTileZoomError):
        TileMatrixSet(2, 4).resolution(5)


def test_matrix_invalid_max_tiles() -> None:
    with pytest.raises(TileLimitExceededError):
        TileMatrixSet(0, 1, max_tiles=0)


def test_tiles_for_bbox_world_and_quadrants() -> None:
    matrix = TileMatrixSet(0, 5)
    assert matrix.tiles_for_bbox(-180, -MAX_LAT, 180, MAX_LAT, 0) == (TileAddress(0, 0, 0),)
    assert matrix.tiles_for_bbox(-180, -MAX_LAT, 180, MAX_LAT, 1) == (
        TileAddress(1, 0, 0),
        TileAddress(1, 1, 0),
        TileAddress(1, 0, 1),
        TileAddress(1, 1, 1),
    )
    assert (
        len(matrix.tiles_for_bbox(-1, -1, 1, 1, 2))
        == MANIFEST["bbox_cases"]["z2_equator_straddle_tiles"]
    )


def test_tiles_for_bbox_exact_boundary_and_point() -> None:
    matrix = TileMatrixSet(0, 5)
    # z=3 tile (4, 3): lon [0, 45], lat from 0 to 40.97957...; max edge must not pull neighbours.
    west, south, east, north = TileAddress(3, 4, 3).bounds_lonlat()
    tiles = matrix.tiles_for_bbox(west, south, east, north, 3)
    assert len(tiles) == MANIFEST["bbox_cases"]["z3_exact_boundary_tiles"]
    assert tiles == (TileAddress(3, 4, 3),)
    assert matrix.tiles_for_bbox(10.0, 10.0, 10.0, 10.0, 4) == (
        TileAddress.from_lonlat(10.0, 10.0, 4),
    )


def test_tiles_for_bbox_covers_every_corner() -> None:
    matrix = TileMatrixSet(0, 12)
    west, south, east, north = -43.3, -23.1, -43.1, -22.8
    tiles = matrix.tiles_for_bbox(west, south, east, north, 12)
    xs = {t.x for t in tiles}
    ys = {t.y for t in tiles}
    assert xs == set(range(min(xs), max(xs) + 1))
    assert len(tiles) == len(xs) * len(ys)
    for lon, lat in ((west, south), (west, north), (east, south), (east, north)):
        assert TileAddress.from_lonlat(lon, lat, 12) in tiles


@pytest.mark.parametrize(
    "bbox",
    [(10, 0, -10, 5), (0, 10, 5, -10), (170, 0, -170, 5)],
)
def test_inverted_or_antimeridian_bbox(bbox: tuple[float, float, float, float]) -> None:
    with pytest.raises(InvalidTileBboxError):
        TileMatrixSet(0, 5).tiles_for_bbox(*bbox, 2)


def test_bbox_outside_extent_or_zoom() -> None:
    matrix = TileMatrixSet(0, 5)
    with pytest.raises(TileCoordinateOutOfRangeError):
        matrix.tiles_for_bbox(-181, 0, 0, 1, 2)
    with pytest.raises(TileCoordinateOutOfRangeError):
        matrix.tiles_for_bbox(0, 0, 1, 86, 2)
    with pytest.raises(InvalidTileZoomError):
        matrix.tiles_for_bbox(0, 0, 1, 1, 6)


def test_tile_limit_exceeded_is_explicit() -> None:
    with pytest.raises(TileLimitExceededError):
        TileMatrixSet(0, 10).tiles_for_bbox(-180, -MAX_LAT, 180, MAX_LAT, 7)  # 16384 tiles
    assert (
        len(TileMatrixSet(0, 10, max_tiles=16384).tiles_for_bbox(-180, -MAX_LAT, 180, MAX_LAT, 7))
        == 16384
    )
    # 64 x 64 = 4096 tiles at z=6 is exactly the default ceiling.
    assert (
        len(TileMatrixSet(0, 10).tiles_for_bbox(-180, -MAX_LAT, 180, MAX_LAT, 6))
        == MAX_TILES_PER_REQUEST
    )
