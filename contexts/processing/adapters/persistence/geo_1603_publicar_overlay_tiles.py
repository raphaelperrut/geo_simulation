"""PostgreSQL state, cache index and outbox for GEO-1603."""

import json
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import UTC, datetime
from hashlib import sha256
from typing import TYPE_CHECKING, Any
from uuid import UUID, uuid4

from contexts.processing.application.geo_1603_publicar_overlay_tiles import (
    PublicationBusyError,
    PublicationRequest,
    PublicationScope,
    PublicationState,
    PublicationUnavailableError,
    RasterMetadata,
    SourceOverlay,
    Tile,
    TileSetPublished,
)
from contexts.processing.domain.event_envelope import EventEnvelope
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import ConnectionFactory

if TYPE_CHECKING:
    from psycopg import Connection

TILESET_KEY = "xyz-rgba-v1"


class PostgresPublications:
    def __init__(self, connections: ConnectionFactory, starts_per_second: int) -> None:
        self._connections = connections
        self._starts_per_second = starts_per_second

    @contextmanager
    def lock(self, scope: PublicationScope) -> Iterator["PublicationSession"]:
        # One active raster job per tenant, across API processes. Connection close releases it
        # even on process death. Each state and journal entry commits before external work.
        lock_key = int.from_bytes(scope.tenant_id.bytes[-8:], "big", signed=True)
        with self._connections.connect("local") as db:
            row = db.execute("SELECT pg_try_advisory_lock(%s)", (lock_key,)).fetchone()
            if row is None or not row[0]:
                raise PublicationBusyError()
            yield PublicationSession(db, scope, self._starts_per_second)

    def lookup(
        self,
        tenant_id: UUID,
        organization_id: str,
        project_id: UUID,
        asset_id: UUID,
        address: str,
    ) -> Tile | None:
        with self._connections.connect("local") as db:
            row = db.execute(
                """
                SELECT manifest->'tiles'->%s::text FROM overlay_publication
                WHERE tenant_id=%s AND organization_id=%s AND project_id=%s AND asset_id=%s
                    AND tileset_key=%s AND state='PUBLISHED'
                """,
                (address, tenant_id, organization_id, project_id, asset_id, TILESET_KEY),
            ).fetchone()
        return Tile(**row[0]) if row and row[0] is not None else None

    def is_published(
        self, tenant_id: UUID, organization_id: str, project_id: UUID, asset_id: UUID
    ) -> bool:
        with self._connections.connect("local") as db:
            row = db.execute(
                """
                SELECT 1 FROM overlay_publication
                WHERE tenant_id=%s AND organization_id=%s AND project_id=%s AND asset_id=%s
                    AND tileset_key=%s AND state='PUBLISHED'
                """,
                (tenant_id, organization_id, project_id, asset_id, TILESET_KEY),
            ).fetchone()
        return row is not None


def _published(payload: dict[str, Any]) -> TileSetPublished:
    return TileSetPublished(
        UUID(payload["tileset_id"]),
        UUID(payload["asset_id"]),
        UUID(payload["project_id"]),
        UUID(payload["run_id"]),
        payload["version"],
        payload["max_zoom"],
    )


class PublicationSession:
    def __init__(
        self, db: "Connection[Any]", scope: PublicationScope, starts_per_second: int
    ) -> None:
        self._db = db
        self._scope = scope
        self._starts_per_second = starts_per_second

    def existing(self, asset_id: UUID) -> TileSetPublished | None:
        row = self._db.execute(
            """
            SELECT o.envelope->'payload'
            FROM overlay_publication p JOIN overlay_publication_outbox o USING (tileset_id)
            WHERE p.tenant_id=%s AND p.organization_id=%s AND p.project_id=%s
                AND p.asset_id=%s AND p.tileset_key=%s AND p.state='PUBLISHED'
            """,
            (
                self._scope.tenant_id,
                self._scope.organization_id,
                self._scope.project_id,
                asset_id,
                TILESET_KEY,
            ),
        ).fetchone()
        return _published(row[0]) if row else None

    def abandoned(self) -> Iterator[tuple[PublicationRequest, tuple[str, ...]]]:
        rows = self._db.execute(
            """
            SELECT tileset_id, organization_id, project_id, actor_id, asset_id, state, run_id,
                   correlation_id, pending_uris
            FROM overlay_publication WHERE tenant_id=%s AND state IN ('CREATED', 'PUBLISHING')
            """,
            (self._scope.tenant_id,),
        ).fetchall()
        for row in rows:
            scope = PublicationScope(self._scope.tenant_id, row[1], row[2], row[3])
            yield (
                PublicationRequest(row[0], scope, row[4], PublicationState(row[5]), row[6], row[7]),
                tuple(row[8]),
            )

    def create(self, source: SourceOverlay) -> PublicationRequest:
        scope = self._scope
        recent = self._db.execute(
            """SELECT count(*) FROM overlay_publication
            WHERE tenant_id=%s AND started_at > now() - interval '1 second'""",
            (scope.tenant_id,),
        ).fetchone()
        if recent is not None and recent[0] >= self._starts_per_second:
            raise PublicationBusyError()
        request = PublicationRequest(
            uuid4(),
            scope,
            source.asset_id,
            PublicationState.CREATED,
            uuid4(),
            uuid4(),
        )
        with self._db.transaction():
            self._db.execute(
                "INSERT INTO run_registry (run_id, project_id, lineage) VALUES (%s, %s, %s)",
                (
                    request.run_id,
                    scope.project_id,
                    json.dumps(
                        {
                            "artifact_id": str(source.asset_id),
                            "artifact_sha256": source.sha256,
                            "producer_job_id": str(source.producer_id),
                            "correlation_id": str(request.correlation_id),
                        }
                    ),
                ),
            )
            self._db.execute(
                """
                INSERT INTO overlay_publication (
                    tileset_id, tenant_id, organization_id, project_id, actor_id, asset_id,
                    tileset_key, cog_sha256, run_id, correlation_id, state
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'CREATED')
                """,
                (
                    request.tileset_id,
                    scope.tenant_id,
                    scope.organization_id,
                    scope.project_id,
                    scope.actor_id,
                    source.asset_id,
                    TILESET_KEY,
                    source.sha256,
                    request.run_id,
                    request.correlation_id,
                ),
            )
        return request

    def start(self, request: PublicationRequest) -> PublicationRequest:
        with self._db.transaction():
            updated = self._db.execute(
                """UPDATE overlay_publication SET state='PUBLISHING', version=1
                WHERE tileset_id=%s AND tenant_id=%s AND state='CREATED' AND version=0""",
                (request.tileset_id, request.scope.tenant_id),
            )
            if updated.rowcount != 1:
                raise PublicationUnavailableError()
            self._run_status(request, "RUNNING")
        return PublicationRequest(
            request.tileset_id,
            request.scope,
            request.asset_id,
            PublicationState.PUBLISHING,
            request.run_id,
            request.correlation_id,
        )

    def _run_status(self, request: PublicationRequest, status: str) -> None:
        self._db.execute(
            """UPDATE run_registry SET status=%s, updated_at=now()
            WHERE run_id=%s AND project_id=%s""",
            (status, request.run_id, request.scope.project_id),
        )

    def reserve(self, request: PublicationRequest, uri: str) -> None:
        updated = self._db.execute(
            """UPDATE overlay_publication SET pending_uris=array_append(pending_uris, %s)
            WHERE tileset_id=%s AND tenant_id=%s AND state='PUBLISHING' AND version=1""",
            (uri, request.tileset_id, request.scope.tenant_id),
        )
        if updated.rowcount != 1:
            raise PublicationUnavailableError()

    def finish(
        self, request: PublicationRequest, metadata: RasterMetadata, tiles: list[Tile]
    ) -> TileSetPublished:
        scope = request.scope
        version = sha256(request.tileset_id.bytes).hexdigest()
        result = TileSetPublished(
            request.tileset_id,
            request.asset_id,
            scope.project_id,
            request.run_id,
            version,
            metadata.max_zoom,
        )
        payload = {
            "tileset_id": str(result.tileset_id),
            "asset_id": str(result.asset_id),
            "project_id": str(result.project_id),
            "run_id": str(result.run_id),
            "version": version,
            "max_zoom": result.max_zoom,
        }
        envelope = EventEnvelope(
            str(uuid4()),
            "IntegrationEvent",
            "TileSetPublished",
            "1.0.0",
            str(scope.tenant_id),
            scope.organization_id,
            str(scope.project_id),
            str(request.tileset_id),
            2,
            datetime.now(UTC),
            str(request.correlation_id),
            None,
            scope.actor_id,
            payload,
        )
        event = asdict(envelope)
        event["occurred_at"] = envelope.occurred_at.isoformat()
        manifest = {
            **asdict(metadata),
            "tiles": {f"{tile.z}/{tile.x}/{tile.y}": asdict(tile) for tile in tiles},
        }
        with self._db.transaction():
            updated = self._db.execute(
                """UPDATE overlay_publication SET manifest=%s::jsonb, state='PUBLISHED', version=2,
                    pending_uris='{}'
                WHERE tileset_id=%s AND tenant_id=%s AND state='PUBLISHING' AND version=1""",
                (json.dumps(manifest), request.tileset_id, scope.tenant_id),
            )
            if updated.rowcount != 1:
                raise PublicationUnavailableError()
            self._db.execute(
                """INSERT INTO overlay_publication_outbox (event_id, tileset_id, envelope)
                VALUES (%s, %s, %s::jsonb)""",
                (UUID(envelope.event_id), request.tileset_id, json.dumps(event)),
            )
            self._run_status(request, "SUCCEEDED")
        return result

    def pending_cleanup(self, request: PublicationRequest) -> tuple[str, ...] | None:
        row = self._db.execute(
            """SELECT pending_uris FROM overlay_publication
            WHERE tileset_id=%s AND tenant_id=%s AND state IN ('CREATED', 'PUBLISHING')""",
            (request.tileset_id, request.scope.tenant_id),
        ).fetchone()
        return tuple(row[0]) if row else None

    def fail(self, request: PublicationRequest) -> None:
        with self._db.transaction():
            updated = self._db.execute(
                """UPDATE overlay_publication
                SET state='FAILED', version=version + 1, pending_uris='{}'
                WHERE tileset_id=%s AND tenant_id=%s
                  AND (state, version) IN (('CREATED', 0), ('PUBLISHING', 1))""",
                (request.tileset_id, request.scope.tenant_id),
            )
            if updated.rowcount != 1:
                raise PublicationUnavailableError()
            self._run_status(request, "FAILED")


class PostgresOverlayRollback:
    """Withdraw an asset on the caller's transaction, retaining the cache journal."""

    def __init__(self, db: "Connection[Any]", scope: PublicationScope) -> None:
        self.db = db
        self.scope = scope

    def unpublish(self, overlay_id: str) -> None:
        scope = self.scope
        row = self.db.execute(
            "SELECT tileset_id, state FROM overlay_publication WHERE tenant_id=%s "
            "AND organization_id=%s AND project_id=%s AND actor_id=%s AND asset_id=%s "
            "AND tileset_key=%s AND state <> 'FAILED' FOR UPDATE",
            (
                scope.tenant_id,
                scope.organization_id,
                scope.project_id,
                scope.actor_id,
                UUID(overlay_id),
                TILESET_KEY,
            ),
        ).fetchone()
        if not row or row[1] not in ("PUBLISHED", "WITHDRAWN"):
            raise PublicationUnavailableError()
        if row[1] == "PUBLISHED":
            self.db.execute(
                "UPDATE overlay_publication SET state='WITHDRAWN' WHERE tileset_id=%s "
                "AND tenant_id=%s AND actor_id=%s AND state='PUBLISHED'",
                (row[0], scope.tenant_id, scope.actor_id),
            )

    def republish(self, overlay_id: str) -> None:
        """Explicit WITHDRAWN -> PUBLISHED on the same row, reusing the retained manifest."""
        scope = self.scope
        row = self.db.execute(
            "SELECT tileset_id, state FROM overlay_publication WHERE tenant_id=%s "
            "AND organization_id=%s AND project_id=%s AND actor_id=%s AND asset_id=%s "
            "AND tileset_key=%s AND state <> 'FAILED' FOR UPDATE",
            (
                scope.tenant_id,
                scope.organization_id,
                scope.project_id,
                scope.actor_id,
                UUID(overlay_id),
                TILESET_KEY,
            ),
        ).fetchone()
        if not row:
            raise LookupError("publication not found")
        if row[1] != "WITHDRAWN":
            raise PublicationUnavailableError()
        self.db.execute(
            "UPDATE overlay_publication SET state='PUBLISHED' WHERE tileset_id=%s "
            "AND tenant_id=%s AND actor_id=%s AND state='WITHDRAWN'",
            (row[0], scope.tenant_id, scope.actor_id),
        )
