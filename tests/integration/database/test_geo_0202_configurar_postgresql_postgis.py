"""GEO-0202@0.2 (VALIDATION_ONLY): valida PostGIS, migrations e integracao do banco.

Valida o que @0.1 entregou (migration 0001, bootstrap, adapters). Schema de negocio e
migrations owner-scoped pertencem a @1.2. Os casos que exigem banco real sao opt-in
(GEO0202_TEST_DATABASE=1, stack docker-compose local); sem opt-in sao marcados skip
com justificativa explicita.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from types import ModuleType

import pytest

from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = pytest.mark.integration_database

ROOT = Path(__file__).resolve().parents[3]
MIGRATIONS = ROOT / "migrations" / "bootstrap"
SKIP_REASON = "requires the dedicated local PostGIS stack (GEO0202_TEST_DATABASE=1, docker compose)"


def test_migrations_are_ordered_and_registered() -> None:
    files = sorted(p.name for p in MIGRATIONS.glob("*.sql"))
    assert files == [
        "0001_geo_0202_configurar_postgresql_postgis.sql",
        "0002_geo_0202_schema_inicial.sql",
        "0003_geo_0203_implementar_repositorios.sql",
        "0004_geo_0204_arquivar_projeto.sql",
        "0005_geo_0206_run_registry_artefatos.sql",
        "0006_geo_0402_persistir_licenseattestation.sql",
        "0007_geo_0404_audit_log_de_fonte_externa.sql",
        "0008_geo_2803_metadados_de_simulacao.sql",
        "0009_geo_0901_configurar_redis_worker.sql",
        "0010_geo_0902_lifecycle_de_editjob.sql",
        "0011_geo_0903_persistir_artefatos_de_job.sql",
        "0012_geo_0901_payload_do_job.sql",
        "0013_geo_0901_tombstone_de_artefatos.sql",
        "0014_geo_1004_router_audit.sql",
        "0015_geo_1701_pilha_de_historico.sql",
        "0016_geo_1603_publicar_overlay_tiles.sql",
        "0017_geo_1702_undo.sql",
        "0018_geo_0489_cenario.sql",
    ]
    assert all(re.fullmatch(r"\d{4}_[a-z0-9_]+\.sql", name) for name in files)
    assert MIGRATIONS / files[0] == setup.MIGRATION
    assert MIGRATIONS / files[1] == setup.MIGRATION_0002
    assert MIGRATIONS / files[2] == setup.MIGRATION_0003
    assert MIGRATIONS / files[3] == setup.MIGRATION_0004
    assert MIGRATIONS / files[4] == setup.MIGRATION_0005
    assert MIGRATIONS / files[5] == setup.MIGRATION_0006
    assert MIGRATIONS / files[6] == setup.MIGRATION_0007
    assert MIGRATIONS / files[7] == setup.MIGRATION_0008
    assert MIGRATIONS / files[8] == setup.MIGRATION_0009
    assert MIGRATIONS / files[9] == setup.MIGRATION_0010
    assert MIGRATIONS / files[10] == setup.MIGRATION_0011
    assert MIGRATIONS / files[11] == setup.MIGRATION_0012
    assert MIGRATIONS / files[12] == setup.MIGRATION_0013
    assert MIGRATIONS / files[13] == setup.MIGRATION_0014
    assert MIGRATIONS / files[14] == setup.MIGRATION_0015
    assert MIGRATIONS / files[15] == setup.MIGRATION_0016
    assert MIGRATIONS / files[16] == setup.MIGRATION_0017
    assert MIGRATIONS / files[17] == setup.MIGRATION_0018


def test_migration_declares_postgis_without_business_schema() -> None:
    sql = setup.MIGRATION.read_text(encoding="utf-8")
    assert "CREATE EXTENSION postgis WITH SCHEMA postgis" in sql
    assert sql.count("CREATE TABLE") == 1
    assert "platform.schema_migrations" in sql


def test_compose_has_no_hardcoded_secret() -> None:
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "postgis/postgis" in compose
    for line in compose.splitlines():
        if "POSTGRES_PASS" in line and ":" in line:
            assert "${" in line.split(":", 1)[1]


@pytest.fixture
def driver() -> ModuleType:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip(SKIP_REASON)
    import psycopg

    setup.bootstrap()
    return psycopg


def _admin(driver: ModuleType):  # type: ignore[no-untyped-def]
    return driver.connect(
        **setup.local_connection_settings(),  # type: ignore[attr-defined]
        user=setup.required_setting("POSTGRES_USER"),  # type: ignore[attr-defined]
        password=setup.required_setting("POSTGRES_PASSWORD"),  # type: ignore[attr-defined]
    )


def test_bootstrap_is_idempotent_and_ledger_matches_migration(driver: ModuleType) -> None:
    assert setup.bootstrap() is False
    with _admin(driver) as admin:
        rows = admin.execute(
            "SELECT version, content_sha256, lineage "
            "FROM platform.schema_migrations ORDER BY version"
        ).fetchall()
    assert rows == [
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
        ("0015", hashlib.sha256(setup.MIGRATION_0015.read_bytes()).hexdigest(), "GEO-1701@1.10"),
        ("0016", hashlib.sha256(setup.MIGRATION_0016.read_bytes()).hexdigest(), "GEO-1603@1.10"),
        ("0017", hashlib.sha256(setup.MIGRATION_0017.read_bytes()).hexdigest(), "GEO-1702@1.10"),
        ("0018", hashlib.sha256(setup.MIGRATION_0018.read_bytes()).hexdigest(), "GEO-0489@1.10"),
    ]


def test_postgis_extension_is_installed_and_functional(driver: ModuleType) -> None:
    with _admin(driver) as admin:
        version, schema = admin.execute(
            """
            SELECT e.extversion, n.nspname FROM pg_extension e
            JOIN pg_namespace n ON n.oid = e.extnamespace WHERE e.extname = 'postgis'
            """
        ).fetchone()
        assert schema == "postgis"
        assert version
        assert admin.execute("SELECT postgis.PostGIS_Version() <> ''").fetchone() == (True,)
        assert admin.execute(
            "SELECT count(*) FROM postgis.spatial_ref_sys WHERE srid = 4326"
        ).fetchone() == (1,)


def test_only_initial_business_tables_exist_after_1_2(driver: ModuleType) -> None:
    with _admin(driver) as admin:
        tables = admin.execute(
            """
            SELECT n.nspname || '.' || c.relname FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname IN ('platform', 'public', 'tenant_local') AND c.relkind IN ('r', 'p')
            ORDER BY 1
            """
        ).fetchall()
    assert [name for (name,) in tables] == [
        "platform.schema_migrations",
        "tenant_local.asset",
        "tenant_local.audit_record",
        "tenant_local.data_source",
        "tenant_local.edit_job",
        "tenant_local.edit_revision",
        "tenant_local.edit_session",
        "tenant_local.editing_outbox",
        "tenant_local.job_artifact",
        "tenant_local.job_artifact_tombstone",
        "tenant_local.layer",
        "tenant_local.license_attestation",
        "tenant_local.overlay_publication",
        "tenant_local.overlay_publication_outbox",
        "tenant_local.processing_job",
        "tenant_local.processing_job_transition",
        "tenant_local.project",
        "tenant_local.router_audit",
        "tenant_local.run_artifact",
        "tenant_local.run_registry",
        "tenant_local.scenario_snapshot",
        "tenant_local.scene",
        "tenant_local.simulation_metadata",
        "tenant_local.source_terms",
        "tenant_local.source_usage_audit",
    ]
