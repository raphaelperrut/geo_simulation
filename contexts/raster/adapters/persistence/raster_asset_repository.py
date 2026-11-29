"""GEO-0203: RasterAsset mapper over the existing tenant_local.asset (no parallel table).

The discriminator ``asset_type = 'RASTER'`` is applied to every read and write (anti type
confusion). No DDL, no DELETE; the connection is bound to the tenant schema by the platform.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Protocol
from uuid import UUID

ASSET_TYPE = "RASTER"
_SHA256 = re.compile(r"[0-9a-f]{64}")
_COLUMNS = "asset_id, project_id, name, epsg, nodata, content_sha256"


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


@dataclass(frozen=True, slots=True)
class RasterAsset:
    asset_id: UUID
    project_id: UUID
    name: str
    epsg: int | None = None
    nodata: float | None = None
    content_sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("name must not be blank")
        if self.content_sha256 is not None and not _SHA256.fullmatch(self.content_sha256):
            raise ValueError("content_sha256 must be a lowercase hex SHA-256")


class RasterAssetRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def save(self, asset: RasterAsset) -> None:
        self._pending.append(
            (
                f"INSERT INTO asset ({_COLUMNS}, asset_type) VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (asset_id) DO UPDATE SET name = excluded.name, "
                "epsg = excluded.epsg, nodata = excluded.nodata, "
                "content_sha256 = excluded.content_sha256 "
                "WHERE asset.asset_type = excluded.asset_type "
                "AND asset.project_id = excluded.project_id",
                (
                    str(asset.asset_id),
                    str(asset.project_id),
                    asset.name,
                    asset.epsg,
                    asset.nodata,
                    asset.content_sha256,
                    ASSET_TYPE,
                ),
            )
        )
        self.flush()

    @staticmethod
    def _load(row: Any) -> RasterAsset:
        return RasterAsset(
            UUID(str(row[0])),
            UUID(str(row[1])),
            row[2],
            row[3],
            None if row[4] is None else float(row[4]),
            row[5],
        )

    def by_id(self, asset_id: UUID) -> RasterAsset | None:
        self.flush()
        row = self._connection.execute(
            f"SELECT {_COLUMNS} FROM asset WHERE asset_id = %s AND asset_type = %s",
            (str(asset_id), ASSET_TYPE),
        ).fetchone()
        return self._load(row) if row else None

    get = by_id

    def find(self, *, project_id: UUID) -> list[RasterAsset]:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM asset WHERE project_id = %s AND asset_type = %s "
            "ORDER BY created_at, asset_id",
            (str(project_id), ASSET_TYPE),
        ).fetchall()
        return [self._load(r) for r in rows]
