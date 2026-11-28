"""GEO-0202 geospatial fixture and PostGIS smoke test."""

import json
import os
from pathlib import Path
from typing import Any

import pytest

from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
)

pytestmark = pytest.mark.geo

FIXTURE = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0202/manifest.json"


@pytest.fixture
def point() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def test_point_fixture_has_consistent_crs(point: dict[str, Any]) -> None:
    assert point["occurrence"] == "GEO-0202@0.1"
    assert point["crs"] == f"EPSG:{point['srid']}" == "EPSG:4326"
    longitude, latitude = point["point_xy"]
    assert -180 <= longitude <= 180
    assert -90 <= latitude <= 90


@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1", reason="requires the local PostGIS scaffold"
)
def test_postgis_preserves_point_srid_and_xy(point: dict[str, Any]) -> None:
    with ConnectionFactory(TenantResolver()).connect("local") as connection:
        row = connection.execute(
            """
            SELECT ST_SRID(geom), ST_X(geom), ST_Y(geom)
            FROM (SELECT ST_SetSRID(ST_MakePoint(%s, %s), %s) AS geom) AS point
            """,
            (*point["point_xy"], point["srid"]),
        ).fetchone()
    assert row is not None
    assert row[0] == point["srid"]
    assert row[1:] == pytest.approx(point["point_xy"])
