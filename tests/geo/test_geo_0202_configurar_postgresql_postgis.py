"""GEO-0202@0.2 (VALIDATION_ONLY): validacao geo/PostGIS (EPSG:4326, round-trip XY/SRID).

Banco real e opt-in (GEO0202_TEST_DATABASE=1); sem opt-in o caso e marcado skip com
justificativa explicita.
"""

from __future__ import annotations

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

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/geo/geo-0202/manifest.json"


@pytest.fixture
def point() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def test_fixture_is_epsg_4326_lon_lat(point: dict[str, Any]) -> None:
    assert point["crs"] == "EPSG:4326" and point["srid"] == 4326
    lon, lat = point["point_xy"]
    assert -180 <= lon <= 180 and -90 <= lat <= 90


@pytest.mark.parametrize("tenant", ["local", "dev-local"])
def test_tenant_resolver_accepts_exact_local_keys(tenant: str) -> None:
    assert TenantResolver().resolve(tenant) == "tenant_local"


@pytest.mark.parametrize("tenant", ["outro", "", "DEV-LOCAL", "local ", "dev-x"])
def test_tenant_resolver_rejects_unknown_keys(tenant: str) -> None:
    with pytest.raises(ValueError, match=r"^Unknown PostgreSQL tenant\.$"):
        TenantResolver().resolve(tenant)


@pytest.mark.skipif(
    os.getenv("GEO0202_TEST_DATABASE") != "1",
    reason="requires the dedicated local PostGIS stack (GEO0202_TEST_DATABASE=1, docker compose)",
)
def test_postgis_roundtrip_srid_xy_and_axis_order(point: dict[str, Any]) -> None:
    lon, lat = point["point_xy"]
    with ConnectionFactory(TenantResolver()).connect("local") as connection:
        row = connection.execute(
            """
            SELECT ST_SRID(g), ST_X(g), ST_Y(g), ST_AsEWKT(g), ST_SRID(ST_Transform(g, 3857))
            FROM (SELECT ST_SetSRID(ST_MakePoint(%s, %s), %s) AS g) AS p
            """,
            (lon, lat, point["srid"]),
        ).fetchone()
    assert row is not None
    assert row[0] == 4326
    assert row[1:3] == pytest.approx((lon, lat))
    assert row[3].startswith("SRID=4326;POINT(")
    assert row[4] == 3857
