"""One-shot local database bootstrap for GEO-0202@0.1."""

import hashlib
import sys
from pathlib import Path

from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    APP_ROLE,
    DatabaseError,
    local_connection_settings,
    required_setting,
)

MIGRATION = (
    Path(__file__).resolve().parents[3]
    / "migrations/bootstrap/0001_geo_0202_configurar_postgresql_postgis.sql"
)
VERSION = "0001"
LINEAGE = "GEO-0202@0.1"
LOCK_ID = 202_001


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

    try:
        migration = MIGRATION.read_bytes()
    except OSError:
        raise DatabaseError("PostgreSQL bootstrap migration 0001 could not be read.") from None
    digest = hashlib.sha256(migration).hexdigest()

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
            if ledger is not None and ledger[0] is not None:
                row = connection.execute(
                    """
                    SELECT content_sha256, lineage FROM platform.schema_migrations
                    WHERE version = %s
                    """,
                    (VERSION,),
                ).fetchone()
                if row != (digest, LINEAGE):
                    raise DatabaseError("Migration 0001 hash or lineage differs from the ledger.")
                installed = connection.execute(
                    """
                    SELECT 1 FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
                    WHERE e.extname = 'postgis' AND n.nspname = 'postgis'
                    """
                ).fetchone()
                if installed is None:
                    raise DatabaseError("PostGIS is missing from the migrated schema.")
                return False

            connection.execute(migration.decode("utf-8"), prepare=False)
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
                (VERSION, digest, LINEAGE),
            )
            return True
    except errors.FeatureNotSupported:
        # CREATE EXTENSION reports an unavailable extension as feature_not_supported.
        raise DatabaseError("PostGIS could not be installed on the PostgreSQL server.") from None
    except psycopg.Error:
        raise DatabaseError(
            "PostgreSQL bootstrap failed. Migration 0001 was not confirmed."
        ) from None


def main() -> int:
    try:
        applied = bootstrap()
    except DatabaseError as error:
        print(error, file=sys.stderr)
        return 1
    print("Migration 0001 applied." if applied else "Migration 0001 already applied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
