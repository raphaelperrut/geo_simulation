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
    validate_schema_identifier,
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


@pytest.mark.parametrize(
    "schema",
    [
        'tenant"x',
        "tenant;drop",
        "tenant_a, public",
        "pg_catalog",
        "information_schema",
        "public",
        "",
    ],
)
def test_schema_identifier_validation_rejects_injection(schema: str) -> None:
    with pytest.raises(ValueError, match="Invalid PostgreSQL tenant schema"):
        validate_schema_identifier(schema)


def test_schema_identifier_validation_accepts_tenant_schema() -> None:
    assert validate_schema_identifier("tenant_local") == "tenant_local"


def test_migration_0002_is_owner_scoped_and_revokes_file_access() -> None:
    text = setup.MIGRATION_0002.read_text(encoding="utf-8")
    assert "OWNER TO migration_role" in text
    assert "FROM PUBLIC" in text
    assert "pg_read_file" in text and "lo_import" in text
    assert "SUPERUSER" not in text.upper()


def test_bootstrap_records_business_schema(driver: ModuleType) -> None:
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
            SELECT n.nspname || '.' || c.relname, pg_get_userbyid(c.relowner)
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname IN ('platform', 'public', 'tenant_local')
              AND c.relkind IN ('r', 'p') ORDER BY 1
            """
        ).fetchall() == [
            ("platform.schema_migrations", "migration_role"),
            ("tenant_local.asset", "migration_role"),
            ("tenant_local.audit_record", "migration_role"),
            ("tenant_local.data_source", "migration_role"),
            ("tenant_local.edit_job", "migration_role"),
            ("tenant_local.edit_revision", "migration_role"),
            ("tenant_local.edit_session", "migration_role"),
            ("tenant_local.editing_outbox", "migration_role"),
            ("tenant_local.job_artifact", "migration_role"),
            ("tenant_local.job_artifact_tombstone", "migration_role"),
            ("tenant_local.layer", "migration_role"),
            ("tenant_local.license_attestation", "migration_role"),
            ("tenant_local.overlay_publication", "migration_role"),
            ("tenant_local.overlay_publication_outbox", "migration_role"),
            ("tenant_local.processing_job", "migration_role"),
            ("tenant_local.processing_job_transition", "migration_role"),
            ("tenant_local.project", "migration_role"),
            ("tenant_local.router_audit", "migration_role"),
            ("tenant_local.run_artifact", "migration_role"),
            ("tenant_local.run_registry", "migration_role"),
            ("tenant_local.scenario_snapshot", "migration_role"),
            ("tenant_local.scene", "migration_role"),
            ("tenant_local.simulation_metadata", "migration_role"),
            ("tenant_local.source_terms", "migration_role"),
            ("tenant_local.source_usage_audit", "migration_role"),
        ]
        assert admin.execute(
            "SELECT version, content_sha256, lineage "
            "FROM platform.schema_migrations ORDER BY version"
        ).fetchall() == [
            ("0001", hashlib.sha256(setup.MIGRATION.read_bytes()).hexdigest(), "GEO-0202@0.1"),
            ("0002", hashlib.sha256(setup.MIGRATION_0002.read_bytes()).hexdigest(), "GEO-0202@1.2"),
            ("0003", hashlib.sha256(setup.MIGRATION_0003.read_bytes()).hexdigest(), "GEO-0203@1.2"),
            ("0004", hashlib.sha256(setup.MIGRATION_0004.read_bytes()).hexdigest(), "GEO-0204@1.2"),
            ("0005", hashlib.sha256(setup.MIGRATION_0005.read_bytes()).hexdigest(), "GEO-0206@1.2"),
            ("0006", hashlib.sha256(setup.MIGRATION_0006.read_bytes()).hexdigest(), "GEO-0402@1.4"),
            ("0007", hashlib.sha256(setup.MIGRATION_0007.read_bytes()).hexdigest(), "GEO-0404@1.4"),
            ("0008", hashlib.sha256(setup.MIGRATION_0008.read_bytes()).hexdigest(), "GEO-2803@1.4"),
            ("0009", hashlib.sha256(setup.MIGRATION_0009.read_bytes()).hexdigest(), "GEO-0901@1.8"),
            ("0010", hashlib.sha256(setup.MIGRATION_0010.read_bytes()).hexdigest(), "GEO-0902@1.8"),
            ("0011", hashlib.sha256(setup.MIGRATION_0011.read_bytes()).hexdigest(), "GEO-0903@1.8"),
            ("0012", hashlib.sha256(setup.MIGRATION_0012.read_bytes()).hexdigest(), "GEO-0901@1.8"),
            ("0013", hashlib.sha256(setup.MIGRATION_0013.read_bytes()).hexdigest(), "GEO-0901@1.8"),
            ("0014", hashlib.sha256(setup.MIGRATION_0014.read_bytes()).hexdigest(), "GEO-1004@1.9"),
            (
                "0015",
                hashlib.sha256(setup.MIGRATION_0015.read_bytes()).hexdigest(),
                "GEO-1701@1.10",
            ),
            (
                "0016",
                hashlib.sha256(setup.MIGRATION_0016.read_bytes()).hexdigest(),
                "GEO-1603@1.10",
            ),
            (
                "0017",
                hashlib.sha256(setup.MIGRATION_0017.read_bytes()).hexdigest(),
                "GEO-1702@1.10",
            ),
            (
                "0018",
                hashlib.sha256(setup.MIGRATION_0018.read_bytes()).hexdigest(),
                "GEO-0489@1.10",
            ),
        ]
        assert admin.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema = 'tenant_local' AND table_name = 'processing_job' "
            "AND column_name = 'payload'"
        ).fetchone() == ("jsonb", "NO", "'{}'::jsonb")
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


def test_bootstrap_rejects_edited_migration_0002(
    driver: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    modified = tmp_path / setup.MIGRATION_0002.name
    modified.write_bytes(setup.MIGRATION_0002.read_bytes() + b"\n-- changed\n")
    monkeypatch.setattr(setup, "MIGRATION_0002", modified)
    with pytest.raises(DatabaseError, match="Migration 0002 hash or lineage"):
        setup.bootstrap()


def test_runtime_is_fail_closed_across_tenants_and_files(driver: ModuleType) -> None:
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    with transactions.transaction("local") as connection:
        with pytest.raises(driver.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("SELECT count(*) FROM platform.schema_migrations")
        with pytest.raises(driver.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("SELECT pg_read_file('/etc/passwd')")
        with pytest.raises(driver.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("CREATE TABLE tenant_local.rogue (id int)")
        with pytest.raises(driver.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("SET ROLE migration_role")
        # Catalogs never expose other tenants' objects through grants.
        assert connection.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_schema NOT IN "
            "('tenant_local', 'postgis', 'pg_catalog', 'information_schema')"
        ).fetchone() == (0,)
