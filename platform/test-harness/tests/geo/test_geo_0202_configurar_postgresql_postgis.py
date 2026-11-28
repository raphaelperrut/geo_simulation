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


class _Rollback(Exception):
    """Force the transaction to roll back so the test leaves no rows."""


@pytest.fixture
def point() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def test_point_fixture_has_consistent_crs(point: dict[str, Any]) -> None:
    assert point["occurrence"] == "GEO-0202@1.2"
    assert point["crs"] == f"EPSG:{point['srid']}" == "EPSG:4326"
    longitude, latitude = point["point_xy"]
    assert -180 <= longitude <= 180
    assert -90 <= latitude <= 90
    ring = point["polygon_xy"]
    assert ring[0] == ring[-1] and len(ring) >= 4
    assert all(-180 <= x <= 180 and -90 <= y <= 90 for x, y in ring)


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


@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1", reason="requires the local PostGIS scaffold"
)
def test_asset_footprint_keeps_srid_and_is_rolled_back(point: dict[str, Any]) -> None:
    from psycopg.errors import CheckViolation, DataException

    from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
        TransactionManager,
    )
    from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

    setup.bootstrap()
    wkt = "POLYGON((" + ", ".join(f"{x} {y}" for x, y in point["polygon_xy"]) + "))"
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    with pytest.raises(_Rollback), transactions.transaction("local") as connection:
        project_id = connection.execute(
            "INSERT INTO project (name) VALUES ('geo-0202') RETURNING project_id"
        ).fetchone()[0]  # type: ignore[index]
        row = connection.execute(
            """
            INSERT INTO asset (project_id, name, footprint)
            VALUES (%s, 'footprint', ST_GeomFromText(%s, %s))
            RETURNING ST_SRID(footprint), ST_Area(footprint) > 0
            """,
            (project_id, wkt, point["srid"]),
        ).fetchone()
        assert row == (point["srid"], True)
        with pytest.raises((CheckViolation, DataException)), connection.transaction():
            connection.execute(
                "INSERT INTO asset (project_id, name, footprint) "
                "VALUES (%s, 'wrong-srid', ST_GeomFromText(%s, 3857))",
                (project_id, wkt),
            )
        raise _Rollback
