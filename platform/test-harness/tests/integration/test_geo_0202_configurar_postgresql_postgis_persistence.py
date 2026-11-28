"""Persistence checks for the GEO-0202 local infrastructure migration."""

import hashlib
import os
from pathlib import Path
from types import ModuleType

import pytest

from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    DatabaseError,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = pytest.mark.integration_database


@pytest.fixture
def driver() -> ModuleType:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("requires a dedicated local PostGIS scaffold database")

    import psycopg

    setup.bootstrap()
    return psycopg


def test_unknown_tenant_is_rejected_before_connecting() -> None:
    with (
        pytest.raises(ValueError, match="Unknown PostgreSQL tenant"),
        ConnectionFactory(TenantResolver()).connect("local, public"),
    ):
        pytest.fail("an unregistered tenant received a connection")


def test_bootstrap_records_infrastructure_only(driver: ModuleType) -> None:
    assert setup.bootstrap() is False
    with driver.connect(
        **setup.local_connection_settings(),  # type: ignore[attr-defined]
        user=setup.required_setting("POSTGRES_USER"),  # type: ignore[attr-defined]
        password=setup.required_setting("POSTGRES_PASSWORD"),  # type: ignore[attr-defined]
    ) as admin:
        assert admin.execute(
            """
            SELECT nspname, pg_get_userbyid(nspowner)
            FROM pg_namespace WHERE nspname IN ('platform', 'postgis', 'tenant_local')
            ORDER BY nspname
            """
        ).fetchall() == [
            ("platform", "migration_role"),
            ("postgis", "migration_role"),
            ("tenant_local", "migration_role"),
        ]
        assert admin.execute(
            """
            SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname IN ('platform', 'public', 'tenant_local')
              AND c.relkind IN ('r', 'p') ORDER BY c.relname
            """
        ).fetchall() == [("schema_migrations",)]
        assert admin.execute(
            "SELECT version, content_sha256, lineage FROM platform.schema_migrations"
        ).fetchall() == [
            ("0001", hashlib.sha256(setup.MIGRATION.read_bytes()).hexdigest(), "GEO-0202@0.1")
        ]
        assert admin.execute(
            """
            SELECT nspname FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
            WHERE extname = 'postgis'
            """
        ).fetchone() == ("postgis",)


def test_bootstrap_rejects_edited_migration(
    driver: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    modified = tmp_path / setup.MIGRATION.name
    modified.write_bytes(setup.MIGRATION.read_bytes() + b"\n-- changed\n")
    monkeypatch.setattr(setup, "MIGRATION", modified)
    with pytest.raises(DatabaseError, match="hash or lineage"):
        setup.bootstrap()


def test_runtime_transactions_use_tenant_path_and_restricted_role(driver: ModuleType) -> None:
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    with transactions.transaction("local") as connection:
        assert connection.info.transaction_status == driver.pq.TransactionStatus.INTRANS
        assert connection.execute(
            """
            SELECT current_user, current_setting('search_path'), PostGIS_Version() <> '',
                   has_schema_privilege(current_user, 'tenant_local', 'CREATE'),
                   has_schema_privilege(current_user, 'platform', 'USAGE'),
                   has_schema_privilege(current_user, 'public', 'USAGE'),
                   (SELECT rolsuper FROM pg_roles WHERE rolname = current_user)
            """
        ).fetchone() == (
            "app_role",
            "pg_catalog, tenant_local, postgis, pg_temp",
            True,
            False,
            False,
            False,
            False,
        )
    assert connection.closed

    with UnitOfWork(transactions).begin("local") as connection:
        assert connection.info.transaction_status == driver.pq.TransactionStatus.INTRANS
    assert connection.closed
