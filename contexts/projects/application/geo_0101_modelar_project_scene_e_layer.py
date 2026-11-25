"""GEO-0101 application layer: local port and use cases for Project/Scene/Layer."""

from __future__ import annotations

from typing import Protocol

from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import (
    LayerKind,
    LayerReference,
    Project,
    Scene,
    Scope,
)


class CrossTenantAccessError(PermissionError):
    """Raised when a caller touches a project outside its tenant/organization."""


class ProjectNotFoundError(LookupError):
    pass


class ProjectRepository(Protocol):
    """Local port; the caller scope is always explicit and checked by the adapter."""

    def save(self, caller: Scope, project: Project) -> None: ...

    def get(self, caller: Scope) -> Project: ...


class ProjectService:
    def __init__(self, repository: ProjectRepository) -> None:
        self._repository = repository

    def create_project(self, scope: Scope, name: str) -> Project:
        project = Project(scope=scope, name=name)
        self._repository.save(scope, project)
        return project

    def create_scene(self, scope: Scope, scene_id: str, name: str) -> Project:
        project = self._repository.get(scope).add_scene(Scene(scope, scene_id, name))
        self._repository.save(scope, project)
        return project

    def set_base_layer(self, scope: Scope, scene_id: str, layer_id: str, asset_id: str) -> Project:
        project = self._repository.get(scope)
        base = LayerReference(scope, layer_id, LayerKind.BASE, asset_id)
        project = project.replace_scene(project.scene(scene_id).with_base(base))
        self._repository.save(scope, project)
        return project

    def add_overlay(
        self,
        scope: Scope,
        scene_id: str,
        layer_id: str,
        asset_id: str,
        z_index: int,
        opacity: float = 1.0,
    ) -> Project:
        project = self._repository.get(scope)
        overlay = LayerReference(scope, layer_id, LayerKind.OVERLAY, asset_id, z_index, opacity)
        project = project.replace_scene(project.scene(scene_id).add_overlay(overlay))
        self._repository.save(scope, project)
        return project

    def remove_overlay(self, scope: Scope, scene_id: str, layer_id: str) -> Project:
        project = self._repository.get(scope)
        project = project.replace_scene(project.scene(scene_id).remove_overlay(layer_id))
        self._repository.save(scope, project)
        return project
