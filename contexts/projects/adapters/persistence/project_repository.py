"""GEO-0203: Project aggregate repository (Project -> Scene -> Layer), tenant-schema scoped.

The connection is already bound to the tenant schema (search_path) by the platform
ConnectionFactory in runtime_role; tenant/schema is never an input here. Every statement is
parameterised, nothing is deleted: removed scenes/layers are deactivated (``active = false``).
"""

from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID

from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import (
    DomainError,
    LayerKind,
    LayerReference,
    Project,
    Scene,
    Scope,
    require_id,
)


class ArchivedProjectError(DomainError):
    """An archived project cannot be modified."""


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


def _uuid(name: str, value: str) -> str:
    try:
        return str(UUID(value))
    except (ValueError, AttributeError, TypeError):
        raise ValueError(f"{name} must be a UUID") from None


def _not_in(column: str, values: list[str]) -> str:
    """SQL fragment with one bind marker per value (markers only, never the values)."""
    if not values:
        return ""
    return f" AND {column} NOT IN ({', '.join(['%s'] * len(values))})"


class ProjectRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def _queue(self, query: str, *params: Any) -> None:
        self._pending.append((query, params))

    def flush(self) -> None:
        """Execute queued statements in order, inside the caller's transaction."""
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def save(self, project: Project) -> None:
        """Persist Project + Scene + Layer atomically (one transaction owned by the caller)."""
        pid = _uuid("project_id", project.scope.project_id)
        self.flush()
        saved = self._connection.execute(
            """
            INSERT INTO project (project_id, name, tenant_id, organization_id)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (project_id) DO UPDATE
                SET name = excluded.name,
                    tenant_id = excluded.tenant_id,
                    organization_id = excluded.organization_id
                WHERE project.archived_at IS NULL
            RETURNING project_id
            """,
            (pid, project.name, project.scope.tenant_id, project.scope.organization_id),
        ).fetchone()
        if saved is None:
            raise ArchivedProjectError("Archived project.")
        scene_ids = [_uuid("scene_id", s.scene_id) for s in project.scenes]
        self._queue(
            "UPDATE scene SET active = false WHERE project_id = %s"
            + _not_in("scene_id", scene_ids),
            pid,
            *scene_ids,
        )
        for scene, scene_id in zip(project.scenes, scene_ids, strict=True):
            self._queue(
                """
                INSERT INTO scene (scene_id, project_id, name, active) VALUES (%s, %s, %s, true)
                ON CONFLICT (scene_id) DO UPDATE SET name = excluded.name, active = true
                WHERE scene.project_id = excluded.project_id
                """,
                scene_id,
                pid,
                scene.name,
            )
            layers = ([scene.base] if scene.base else []) + list(scene.overlays)
            layer_ids = [_uuid("layer_id", layer.layer_id) for layer in layers]
            self._queue(
                "UPDATE layer SET active = false WHERE scene_id = %s"
                + _not_in("layer_id", layer_ids),
                scene_id,
                *layer_ids,
            )
            for layer, layer_id in zip(layers, layer_ids, strict=True):
                self._queue(
                    """
                    INSERT INTO layer
                        (layer_id, scene_id, project_id, kind, asset_id, z_index, opacity, active)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, true)
                    ON CONFLICT (layer_id) DO UPDATE
                        SET kind = excluded.kind, asset_id = excluded.asset_id,
                            z_index = excluded.z_index, opacity = excluded.opacity, active = true
                    WHERE layer.scene_id = excluded.scene_id
                    """,
                    layer_id,
                    scene_id,
                    pid,
                    layer.kind.value,
                    layer.asset_id,
                    layer.z_index,
                    float(layer.opacity),
                )
        self.flush()

    def by_id(self, project_id: str) -> Project | None:
        """Return the project from the connection's tenant schema, or None (also cross-tenant)."""
        self.flush()
        pid = _uuid("project_id", project_id)
        row = self._connection.execute(
            "SELECT name, tenant_id, organization_id, archived_at "
            "FROM project WHERE project_id = %s",
            (pid,),
        ).fetchone()
        if row is None or row[1] is None or row[2] is None:
            return None
        scope = Scope(tenant_id=row[1], organization_id=row[2], project_id=pid)
        scenes = []
        for scene_id, name in self._connection.execute(
            "SELECT scene_id, name FROM scene WHERE project_id = %s AND active = true "
            "ORDER BY created_at, scene_id",
            (pid,),
        ).fetchall():
            base: LayerReference | None = None
            overlays: list[LayerReference] = []
            for layer_id, kind, asset_id, z_index, opacity in self._connection.execute(
                "SELECT layer_id, kind, asset_id, z_index, opacity FROM layer "
                "WHERE scene_id = %s AND active = true ORDER BY z_index, layer_id",
                (str(scene_id),),
            ).fetchall():
                layer = LayerReference(
                    scope, str(layer_id), LayerKind(kind), asset_id, int(z_index), float(opacity)
                )
                if layer.kind is LayerKind.BASE:
                    base = layer
                else:
                    overlays.append(layer)
            scenes.append(Scene(scope, str(scene_id), name, base, tuple(overlays)))
        return Project(scope, row[0], tuple(scenes), archived_at=row[3])

    get = by_id

    def find(self, *, name: str | None = None) -> list[Project]:
        self.flush()
        if name is None:
            rows = self._connection.execute(
                "SELECT project_id FROM project WHERE archived_at IS NULL "
                "ORDER BY created_at, project_id"
            ).fetchall()
        else:
            rows = self._connection.execute(
                "SELECT project_id FROM project WHERE name = %s AND archived_at IS NULL "
                "ORDER BY created_at, project_id",
                (name,),
            ).fetchall()
        found = (self.by_id(str(r[0])) for r in rows)
        return [p for p in found if p is not None]

    def create(self, scope: Scope, name: str) -> Project:
        project = Project(scope, name)
        self._connection.execute(
            "INSERT INTO project (project_id, name, tenant_id, organization_id) "
            "VALUES (%s, %s, %s, %s)",
            (
                _uuid("project_id", scope.project_id),
                project.name,
                scope.tenant_id,
                scope.organization_id,
            ),
        )
        return project

    def list_active(
        self, tenant_id: str, organization_id: str, *, limit: int, offset: int
    ) -> list[Project]:
        rows = self._connection.execute(
            "SELECT project_id, name FROM project "
            "WHERE tenant_id = %s AND organization_id = %s AND archived_at IS NULL "
            "ORDER BY created_at, project_id LIMIT %s OFFSET %s",
            (tenant_id, organization_id, limit, offset),
        ).fetchall()
        return [
            Project(Scope(tenant_id, organization_id, str(project_id)), name)
            for project_id, name in rows
        ]

    def open(self, scope: Scope, *, for_update: bool = False) -> Project | None:
        return self._scoped_project(
            scope,
            "SELECT name, archived_at FROM project WHERE ",
            suffix=" FOR UPDATE" if for_update else "",
        )

    def _open_archived(self, scope: Scope) -> Project | None:
        return self._scoped_project(
            scope,
            "SELECT name, archived_at FROM project WHERE ",
            suffix=" AND archived_at IS NOT NULL",
        )

    def rename(self, scope: Scope, name: str) -> Project | None:
        updated = self._scoped_project(
            scope,
            "UPDATE project SET name = %s WHERE ",
            (require_id("name", name),),
            " AND archived_at IS NULL RETURNING name, archived_at",
        )
        if updated is None and self._open_archived(scope) is not None:
            raise ArchivedProjectError("Archived project.")
        return updated

    def archive(self, scope: Scope) -> Project | None:
        archived = self._scoped_project(
            scope,
            "UPDATE project SET archived_at = CURRENT_TIMESTAMP WHERE ",
            suffix=" AND archived_at IS NULL RETURNING name, archived_at",
        )
        return archived if archived is not None else self._open_archived(scope)

    def _scoped_project(
        self, scope: Scope, query: str, params: tuple[str, ...] = (), suffix: str = ""
    ) -> Project | None:
        row = self._connection.execute(
            query + "project_id = %s AND tenant_id = %s AND organization_id = %s" + suffix,
            (
                *params,
                _uuid("project_id", scope.project_id),
                scope.tenant_id,
                scope.organization_id,
            ),
        ).fetchone()
        return None if row is None else Project(scope, row[0], archived_at=row[1])
