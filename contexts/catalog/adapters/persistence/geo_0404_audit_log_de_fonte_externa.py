"""Tenant-scoped, append-only repository for external source usage audit events."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from contexts.catalog.adapters.persistence.source_terms_repository import Connection
from contexts.catalog.domain.provider_policy import BoundingPolygon
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent

_COLUMNS = (
    "audit_id, project_id, source_id, actor_id, provider_policy_id, policy_version, "
    "event_kind, operation, decision, occurred_at, attestation_id, zoom, tiles, "
    "raster_window, correlation_id"
)
_SELECT = _COLUMNS + ", ST_AsEWKT(bbox, 17)"


class SourceUsageAuditRepository:
    def __init__(self, connection: Connection, *, tenant_id: str) -> None:
        if not isinstance(tenant_id, str) or not tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        self._connection = connection
        self._tenant_id = tenant_id

    def save(self, event: SourceUsageAuditEvent) -> None:
        self._connection.execute(
            f"INSERT INTO source_usage_audit (tenant_id, {_COLUMNS}, bbox) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                self._tenant_id,
                event.audit_id,
                event.project_id,
                event.source_id,
                event.actor_id,
                event.provider_policy_id,
                event.policy_version,
                event.event_kind,
                event.operation,
                event.decision,
                event.occurred_at,
                event.attestation_id,
                event.zoom,
                None if event.tiles is None else list(event.tiles),
                event.raster_window,
                event.correlation_id,
                None if event.bbox is None else event.bbox.to_ewkt(),
            ),
        )

    def by_id(self, audit_id: UUID) -> SourceUsageAuditEvent | None:
        row = self._connection.execute(
            f"SELECT {_SELECT} FROM source_usage_audit WHERE tenant_id = %s AND audit_id = %s",
            (self._tenant_id, audit_id),
        ).fetchone()
        return None if row is None else self._load(row)

    def list_by_source(self, source_id: str) -> list[SourceUsageAuditEvent]:
        rows = self._connection.execute(
            f"SELECT {_SELECT} FROM source_usage_audit WHERE tenant_id = %s AND source_id = %s "
            "ORDER BY occurred_at, audit_id",
            (self._tenant_id, source_id),
        ).fetchall()
        return [self._load(row) for row in rows]

    @staticmethod
    def _load(row: tuple[Any, ...]) -> SourceUsageAuditEvent:
        return SourceUsageAuditEvent(
            audit_id=row[0],
            project_id=row[1],
            source_id=row[2],
            actor_id=row[3],
            provider_policy_id=row[4],
            policy_version=row[5],
            event_kind=row[6],
            operation=row[7],
            decision=row[8],
            occurred_at=row[9],
            attestation_id=row[10],
            zoom=row[11],
            tiles=None if row[12] is None else tuple(row[12]),
            raster_window=row[13],
            correlation_id=row[14],
            bbox=None if row[15] is None else BoundingPolygon.from_ewkt(row[15]),
        )
