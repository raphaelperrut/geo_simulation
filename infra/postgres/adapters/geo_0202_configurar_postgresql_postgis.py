"""PostgreSQL runtime for the local PLATFORM scaffold."""

from __future__ import annotations

import os
import re
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from psycopg import Connection


APP_ROLE = "app_role"
SCHEMA_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,40}")
RESERVED_SCHEMA_PREFIXES = ("pg_", "information_schema")
RESERVED_SCHEMAS = frozenset({"public", "platform", "postgis"})


class DatabaseError(RuntimeError):
    """A database failure safe to report without connection or query details."""


def required_setting(name: str) -> str:
    value = os.environ.get(name, "")
    if not value or value.startswith("replace_with_"):
        raise DatabaseError(f"Set {name} before connecting to PostgreSQL.")
    return value


def local_connection_settings() -> dict[str, str]:
    return {
        "host": "127.0.0.1",
        "port": required_setting("POSTGRES_PORT"),
        "dbname": required_setting("POSTGRES_DB"),
        "connect_timeout": "5",
    }


def validate_schema_identifier(schema: str) -> str:
    """Reject tenant schema names that could alter DDL, search_path or catalogs."""
    if (
        not SCHEMA_PATTERN.fullmatch(schema)
        or schema.startswith(RESERVED_SCHEMA_PREFIXES)
        or schema in RESERVED_SCHEMAS
    ):
        raise ValueError("Invalid PostgreSQL tenant schema.")
    return schema


class TenantResolver:
    """Resolve an already authorized tenant key from server-side context."""

    def resolve(self, tenant: str) -> str:
        if tenant not in {"local", "dev-local"}:
            raise ValueError("Unknown PostgreSQL tenant.")
        return validate_schema_identifier("tenant_local")


class ConnectionFactory:
    def __init__(self, resolver: TenantResolver) -> None:
        self._resolver = resolver

    @contextmanager
    def connect(self, tenant: str) -> Iterator[Connection]:
        schema = self._resolver.resolve(tenant)

        try:
            import psycopg
            from psycopg import sql
        except ImportError:
            raise DatabaseError("The PostgreSQL adapter requires psycopg and libpq.") from None

        try:
            connection = psycopg.connect(
                **local_connection_settings(),  # type: ignore[arg-type]
                user=APP_ROLE,
                password=required_setting("POSTGRES_APP_PASSWORD"),
                autocommit=True,
            )
            with connection:
                connection.execute(
                    sql.SQL("SET SESSION search_path TO pg_catalog, {}, postgis, pg_temp").format(
                        sql.Identifier(schema)
                    ),
                )
                try:
                    yield connection
                finally:
                    # Never leak role or search_path state to the next tenant.
                    if not connection.closed:
                        connection.execute("DISCARD ALL")
        except psycopg.Error:
            raise DatabaseError("PostgreSQL runtime operation failed.") from None


class TransactionManager:
    def __init__(self, connections: ConnectionFactory) -> None:
        self._connections = connections

    @contextmanager
    def transaction(self, tenant: str) -> Iterator[Connection]:
        with self._connections.connect(tenant) as connection, connection.transaction():
            yield connection


class UnitOfWork:
    def __init__(self, transactions: TransactionManager) -> None:
        self._transactions = transactions

    def begin(self, tenant: str) -> AbstractContextManager[Connection]:
        return self._transactions.transaction(tenant)
