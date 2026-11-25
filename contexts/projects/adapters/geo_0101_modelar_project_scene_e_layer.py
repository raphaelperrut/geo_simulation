"""GEO-0101 in-memory adapter for the ProjectRepository port (tenant-isolated)."""

from __future__ import annotations

from contexts.projects.application.geo_0101_modelar_project_scene_e_layer import (
    CrossTenantAccessError,
    ProjectNotFoundError,
)
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Project, Scope


class InMemoryProjectRepository:
    """Projects are keyed by project_id; any other tenant/organization is denied."""

    def __init__(self) -> None:
        self._projects: dict[str, Project] = {}

    def _check(self, caller: Scope) -> None:
        existing = self._projects.get(caller.project_id)
        if existing is not None and (
            existing.scope.tenant_id != caller.tenant_id
            or existing.scope.organization_id != caller.organization_id
        ):
            raise CrossTenantAccessError("project belongs to another tenant or organization")

    def save(self, caller: Scope, project: Project) -> None:
        if project.scope != caller:
            raise CrossTenantAccessError("caller scope differs from project scope")
        self._check(caller)
        self._projects[caller.project_id] = project

    def get(self, caller: Scope) -> Project:
        self._check(caller)
        try:
            return self._projects[caller.project_id]
        except KeyError:
            raise ProjectNotFoundError(caller.project_id) from None
