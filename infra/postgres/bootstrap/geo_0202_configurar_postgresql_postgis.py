"""One-shot local database bootstrap for the ordered migrations through GEO-0489@1.10 (0018)."""

import hashlib
import sys
from pathlib import Path

from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    APP_ROLE,
    DatabaseError,
    local_connection_settings,
    required_setting,
)

MIGRATIONS_DIR = Path(__file__).resolve().parents[3] / "migrations/bootstrap"
MIGRATION = MIGRATIONS_DIR / "0001_geo_0202_configurar_postgresql_postgis.sql"
MIGRATION_0002 = MIGRATIONS_DIR / "0002_geo_0202_schema_inicial.sql"
MIGRATION_0003 = MIGRATIONS_DIR / "0003_geo_0203_implementar_repositorios.sql"
MIGRATION_0004 = MIGRATIONS_DIR / "0004_geo_0204_arquivar_projeto.sql"
MIGRATION_0005 = MIGRATIONS_DIR / "0005_geo_0206_run_registry_artefatos.sql"
MIGRATION_0006 = MIGRATIONS_DIR / "0006_geo_0402_persistir_licenseattestation.sql"
MIGRATION_0007 = MIGRATIONS_DIR / "0007_geo_0404_audit_log_de_fonte_externa.sql"
MIGRATION_0008 = MIGRATIONS_DIR / "0008_geo_2803_metadados_de_simulacao.sql"
MIGRATION_0009 = MIGRATIONS_DIR / "0009_geo_0901_configurar_redis_worker.sql"
MIGRATION_0010 = MIGRATIONS_DIR / "0010_geo_0902_lifecycle_de_editjob.sql"
MIGRATION_0011 = MIGRATIONS_DIR / "0011_geo_0903_persistir_artefatos_de_job.sql"
MIGRATION_0012 = MIGRATIONS_DIR / "0012_geo_0901_payload_do_job.sql"
MIGRATION_0013 = MIGRATIONS_DIR / "0013_geo_0901_tombstone_de_artefatos.sql"
MIGRATION_0014 = MIGRATIONS_DIR / "0014_geo_1004_router_audit.sql"
MIGRATION_0015 = MIGRATIONS_DIR / "0015_geo_1701_pilha_de_historico.sql"
MIGRATION_0016 = MIGRATIONS_DIR / "0016_geo_1603_publicar_overlay_tiles.sql"
MIGRATION_0017 = MIGRATIONS_DIR / "0017_geo_1702_undo.sql"
MIGRATION_0018 = MIGRATIONS_DIR / "0018_geo_0489_cenario.sql"
VERSION = "0001"
LINEAGE = "GEO-0202@0.1"
LOCK_ID = 202_001


def _current_migrations() -> tuple[tuple[str, Path, str], ...]:
    # Resolved at call time so tests can substitute a migration path.
    return (
        (VERSION, MIGRATION, LINEAGE),
        ("0002", MIGRATION_0002, "GEO-0202@1.2"),
        ("0003", MIGRATION_0003, "GEO-0203@1.2"),
        ("0004", MIGRATION_0004, "GEO-0204@1.2"),
        ("0005", MIGRATION_0005, "GEO-0206@1.2"),
        ("0006", MIGRATION_0006, "GEO-0402@1.4"),
        ("0007", MIGRATION_0007, "GEO-0404@1.4"),
        ("0008", MIGRATION_0008, "GEO-2803@1.4"),
        ("0009", MIGRATION_0009, "GEO-0901@1.8"),
        ("0010", MIGRATION_0010, "GEO-0902@1.8"),
        ("0011", MIGRATION_0011, "GEO-0903@1.8"),
        ("0012", MIGRATION_0012, "GEO-0901@1.8"),
        ("0013", MIGRATION_0013, "GEO-0901@1.8"),
        ("0014", MIGRATION_0014, "GEO-1004@1.9"),
        ("0015", MIGRATION_0015, "GEO-1701@1.10"),
        ("0016", MIGRATION_0016, "GEO-1603@1.10"),
        ("0017", MIGRATION_0017, "GEO-1702@1.10"),
        ("0018", MIGRATION_0018, "GEO-0489@1.10"),
    )


def bootstrap() -> bool:
    """Return True on first apply and False when the tracked migration is already applied."""
    try:
        import psycopg
        from psycopg import errors, sql
    except ImportError:
        raise DatabaseError("The PostgreSQL adapter requires psycopg and libpq.") from None

    admin = required_setting("POSTGRES_USER")
    admin_password = required_setting("POSTGRES_PASSWORD")
    app_password = required_setting("POSTGRES_APP_PASSWORD")
    if admin_password == app_password:
        raise DatabaseError("Configure separate admin and application passwords.")

    sources: list[tuple[str, str, str, str]] = []
    for version, path, lineage in _current_migrations():
        try:
            content = path.read_bytes()
        except OSError:
            raise DatabaseError(
                f"PostgreSQL bootstrap migration {version} could not be read."
            ) from None
        sources.append(
            (version, lineage, hashlib.sha256(content).hexdigest(), content.decode("utf-8"))
        )

    try:
        with psycopg.connect(
            **local_connection_settings(),  # type: ignore[arg-type]
            user=admin,
            password=admin_password,
        ) as connection:
            connection.execute("SET LOCAL search_path TO pg_catalog, pg_temp")
            connection.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_ID,))

            available = connection.execute(
                "SELECT 1 FROM pg_available_extensions WHERE name = 'postgis'"
            ).fetchone()
            if available is None:
                raise DatabaseError("PostGIS is unavailable on the PostgreSQL server.")

            ledger = connection.execute(
                "SELECT to_regclass('platform.schema_migrations')"
            ).fetchone()
            recorded: dict[str, tuple[str, str]] = {}
            if ledger is not None and ledger[0] is not None:
                recorded = {
                    version: (digest, lineage)
                    for version, digest, lineage in connection.execute(
                        "SELECT version, content_sha256, lineage FROM platform.schema_migrations"
                    ).fetchall()
                }
                installed = connection.execute(
                    """
                    SELECT 1 FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
                    WHERE e.extname = 'postgis' AND n.nspname = 'postgis'
                    """
                ).fetchone()
                if installed is None:
                    raise DatabaseError("PostGIS is missing from the migrated schema.")

            pending = []
            for version, lineage, digest, text in sources:
                if version in recorded:
                    if recorded[version] != (digest, lineage):
                        raise DatabaseError(
                            f"Migration {version} hash or lineage differs from the ledger."
                        )
                else:
                    pending.append((version, lineage, digest, text))
            if not pending:
                return False

            for version, lineage, digest, text in pending:
                connection.execute(text, prepare=False)
                if version == VERSION:
                    # Send a SCRAM verifier so the plaintext password never enters SQL.
                    verifier = connection.pgconn.encrypt_password(
                        app_password.encode(), APP_ROLE.encode(), b"scram-sha-256"
                    ).decode("ascii")
                    connection.execute("SET LOCAL log_statement TO 'none'")
                    connection.execute("SET LOCAL log_min_error_statement TO 'panic'")
                    connection.execute("SET LOCAL log_min_duration_statement TO -1")
                    connection.execute(
                        sql.SQL("ALTER ROLE {} PASSWORD {}").format(
                            sql.Identifier(APP_ROLE), sql.Literal(verifier)
                        )
                    )
                connection.execute(
                    """
                    INSERT INTO platform.schema_migrations (version, content_sha256, lineage)
                    VALUES (%s, %s, %s)
                    """,
                    (version, digest, lineage),
                )
            return True
    except errors.FeatureNotSupported:
        # CREATE EXTENSION reports an unavailable extension as feature_not_supported.
        raise DatabaseError("PostGIS could not be installed on the PostgreSQL server.") from None
    except psycopg.Error:
        raise DatabaseError("PostgreSQL bootstrap failed. Migrations were not confirmed.") from None


def main() -> int:
    try:
        applied = bootstrap()
    except DatabaseError as error:
        print(error, file=sys.stderr)
        return 1
    print("Migrations applied." if applied else "Migrations already applied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
