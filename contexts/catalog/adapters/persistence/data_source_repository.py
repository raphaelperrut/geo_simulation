"""GEO-0203: DataSource repository over tenant_local.data_source (runtime_role, no DELETE)."""

from __future__ import annotations

import json
from typing import Any, Protocol
from uuid import UUID

from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    Scope,
    SourceKind,
)

_COLUMNS = (
    "data_source_id, tenant_id, organization_id, source_id, owner_principal_id, kind, location, "
    "provider_policy_id, provider_id, license_text_hash, geo_spec"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


def _spec_to_json(spec: GeoSpec) -> str:
    # psycopg 3 sends str as an untyped literal, so Postgres coerces it to jsonb on INSERT
    # (checked by test_postgres_runtime_role_roundtrip_and_no_delete); SQLite stores text.
    t, b, n = spec.transform, spec.bounds, spec.nodata
    return json.dumps(
        {
            "epsg": spec.epsg,
            "transform": [t.a, t.b, t.c, t.d, t.e, t.f],
            "bounds": [b.min_x, b.min_y, b.max_x, b.max_y],
            "nodata": {"mode": n.mode.value, "value": n.value},
        },
        sort_keys=True,
    )


def _spec_from_json(raw: Any) -> GeoSpec:
    doc = json.loads(raw) if isinstance(raw, str) else raw
    return GeoSpec(
        doc["epsg"],
        Affine(*doc["transform"]),
        Bounds(*doc["bounds"]),
        NoData(NoDataMode(doc["nodata"]["mode"]), doc["nodata"]["value"]),
    )


class DataSourceRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def save(self, source: DataSource) -> None:
        self._pending.append(
            (
                f"""
                INSERT INTO data_source ({_COLUMNS})
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (data_source_id) DO UPDATE
                    SET location = excluded.location,
                        provider_policy_id = excluded.provider_policy_id,
                        provider_id = excluded.provider_id,
                        license_text_hash = excluded.license_text_hash,
                        geo_spec = excluded.geo_spec
                WHERE data_source.tenant_id = excluded.tenant_id
                """,
                (
                    str(source.data_source_id),
                    source.scope.tenant_id,
                    source.scope.organization_id,
                    source.source_id,
                    source.owner_principal_id,
                    source.kind.value,
                    source.location,
                    source.provider_policy_id,
                    source.provider_id,
                    source.license_text_hash,
                    _spec_to_json(source.spec),
                ),
            )
        )
        self.flush()

    def _load(self, rows: list[Any]) -> list[DataSource]:
        return [
            DataSource(
                scope=Scope(r[1], r[2]),
                source_id=r[3],
                owner_principal_id=r[4],
                kind=SourceKind(r[5]),
                location=r[6],
                provider_policy_id=r[7],
                provider_id=r[8],
                spec=_spec_from_json(r[10]),
                data_source_id=UUID(str(r[0])),
                license_text_hash=r[9],
            )
            for r in rows
        ]

    def by_id(self, data_source_id: UUID) -> DataSource | None:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM data_source WHERE data_source_id = %s",
            (str(data_source_id),),
        ).fetchall()
        loaded = self._load(rows)
        return loaded[0] if loaded else None

    get = by_id

    def find(self, *, tenant_id: str, kind: SourceKind | None = None) -> list[DataSource]:
        """List the sources of one tenant scope (``tenant_id`` is a filter, never a schema)."""
        self.flush()
        query = f"SELECT {_COLUMNS} FROM data_source WHERE tenant_id = %s"
        params: tuple[Any, ...] = (tenant_id,)
        if kind is not None:
            query += " AND kind = %s"
            params += (kind.value,)
        return self._load(
            self._connection.execute(query + " ORDER BY source_id", params).fetchall()
        )

    def list_sources(
        self,
        tenant_id: str,
        organization_id: str,
        *,
        limit: int,
        offset: int,
        kind: SourceKind | None = None,
    ) -> list[DataSource]:
        self.flush()
        query = f"SELECT {_COLUMNS} FROM data_source WHERE tenant_id = %s AND organization_id = %s"
        params: tuple[Any, ...] = (tenant_id, organization_id)
        if kind is not None:
            query += " AND kind = %s"
            params += (kind.value,)
        rows = self._connection.execute(
            query + " ORDER BY source_id LIMIT %s OFFSET %s", (*params, limit, offset)
        ).fetchall()
        return self._load(rows)

    def open(self, scope: Scope, data_source_id: UUID) -> DataSource | None:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM data_source "
            "WHERE data_source_id = %s AND tenant_id = %s AND organization_id = %s",
            (str(data_source_id), scope.tenant_id, scope.organization_id),
        ).fetchall()
        return self._load(rows)[0] if rows else None

    def open_by_source_id(self, scope: Scope, source_id: str) -> DataSource | None:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM data_source "
            "WHERE tenant_id = %s AND source_id = %s AND organization_id = %s",
            (scope.tenant_id, source_id, scope.organization_id),
        ).fetchall()
        return self._load(rows)[0] if rows else None
