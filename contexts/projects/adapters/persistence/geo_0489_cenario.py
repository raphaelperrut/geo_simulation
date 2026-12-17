"""Immutable snapshots of the project's accepted edits."""

import json
from collections.abc import Callable
from hashlib import sha256
from typing import Any
from uuid import UUID

from contexts.projects.adapters.persistence.project_repository import (
    ArchivedProjectError,
    Connection,
    ProjectRepository,
)
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope

MAX_BYTES = 16384
type Payload = dict[str, Any]


class SnapshotTooLarge(ValueError):
    pass


def canonical(payload: Payload) -> bytes:
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    if len(encoded) > MAX_BYTES:
        raise SnapshotTooLarge
    return encoded


class ScenarioRepository:
    def __init__(self, db: Connection, scope: Scope, artifact_tenant: UUID) -> None:
        self.db = db
        self.scope = scope
        self.key = (scope.tenant_id, scope.organization_id, UUID(scope.project_id))
        self.artifact_tenant = artifact_tenant

    def save(self, body: Payload, history: Callable[[], list[Payload]]) -> Payload | None:
        # A separate statement acquires the lock before MAX sees a fresh READ COMMITTED
        # snapshot. Archive uses this same row, even for a project's first save.
        project = ProjectRepository(self.db).open(self.scope, for_update=True)
        if project is None:
            return None
        if project.archived_at is not None:
            raise ArchivedProjectError("Archived project.")
        payload = dict(body, layers=history())
        encoded = canonical(payload)
        # PostgreSQL expands numeric exponents in jsonb::text. Enforce the DB limit
        # before hashing even when that representation exceeds the JSON input size.
        raw = encoded.decode()
        if (
            self.db.execute("SELECT octet_length(%s::jsonb::text)", (raw,)).fetchone()[0]
            > MAX_BYTES
        ):
            raise SnapshotTooLarge
        digest = sha256(encoded).hexdigest()
        version, created = self.db.execute(
            """INSERT INTO scenario_snapshot
               (tenant_id, organization_id, project_id, version, payload, hash)
               SELECT %s, %s, %s, COALESCE(MAX(version) + 1, 1), %s::jsonb, %s
               FROM scenario_snapshot
               WHERE tenant_id=%s AND organization_id=%s AND project_id=%s
               RETURNING version, created_at""",
            (*self.key, raw, digest, *self.key),
        ).fetchone()
        return dict(payload, version=version, created_at=created, hash=digest)

    def latest(self, cached: Callable[[Payload], bool]) -> Payload | None:
        if ProjectRepository(self.db).open(self.scope) is None:
            return None
        row = self.db.execute(
            """SELECT payload, version, created_at, hash FROM scenario_snapshot
               WHERE tenant_id=%s AND organization_id=%s AND project_id=%s
               ORDER BY version DESC LIMIT 1""",
            self.key,
        ).fetchone()
        if row is None:
            return None
        payload, version, created, digest = row
        base = payload["base_ref"]
        base["available"] = self._base_exists(base, cached)
        layers = payload["layers"]
        ids = [UUID(layer["overlay_id"]) for layer in layers if layer["overlay_id"]]
        published = set()
        if ids and base["available"]:
            published = {
                str(r[0])
                for r in self.db.execute(
                    """SELECT asset_id FROM overlay_publication WHERE tenant_id=%s
                       AND organization_id=%s AND project_id=%s AND state='PUBLISHED'
                       AND asset_id=ANY(%s::uuid[])""",
                    (self.artifact_tenant, self.scope.organization_id, self.key[2], ids),
                ).fetchall()
            }
        for layer in layers:
            layer["available"] = layer["overlay_id"] in published
        return dict(payload, version=version, created_at=created, hash=digest)

    def _base_exists(self, base: Payload, cached: Callable[[Payload], bool]) -> bool:
        if "preload_id" in base:
            return cached(base)
        if "asset_id" in base:
            return (
                self.db.execute(
                    """SELECT 1 FROM asset a JOIN project p USING (project_id)
                   WHERE p.tenant_id=%s AND p.organization_id=%s AND p.project_id=%s
                   AND a.asset_id=%s""",
                    (*self.key, base["asset_id"]),
                ).fetchone()
                is not None
            )
        return (
            self.db.execute(
                """SELECT 1 FROM job_artifact a
               WHERE a.tenant_id=%s AND a.project_id=%s AND a.artifact_id=%s
               AND a.role IN ('patch','output') AND NOT EXISTS (
                 SELECT 1 FROM job_artifact_tombstone t WHERE t.tenant_id=a.tenant_id
                 AND t.project_id=a.project_id AND t.artifact_id=a.artifact_id)""",
                (self.artifact_tenant, self.key[2], base["artifact_id"]),
            ).fetchone()
            is not None
        )
