"""GEO-0101 — Project, Scene and LayerReference aggregates (pure domain, stdlib only).

The base layer is immutable reference data; overlays are reversible edits stacked on top of
it. Every entity carries tenant_id, organization_id and project_id (Phase A condition).
Layers only hold opaque asset identifiers: no import of Raster/Storage models.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum


class DomainError(ValueError):
    """Base class for Projects invariant violations."""


class InvalidIdentifierError(DomainError):
    pass


class InvalidLayerError(DomainError):
    pass


class SceneInvariantError(DomainError):
    pass


class ScopeMismatchError(DomainError):
    pass


class LayerKind(StrEnum):
    BASE = "BASE"
    OVERLAY = "OVERLAY"


def require_id(name: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise InvalidIdentifierError(f"{name} must be a non-empty string without padding")
    return value


@dataclass(frozen=True, slots=True)
class Scope:
    """Tenant scope shared by every Projects entity."""

    tenant_id: str
    organization_id: str
    project_id: str

    def __post_init__(self) -> None:
        require_id("tenant_id", self.tenant_id)
        require_id("organization_id", self.organization_id)
        require_id("project_id", self.project_id)


@dataclass(frozen=True, slots=True)
class LayerReference:
    scope: Scope
    layer_id: str
    kind: LayerKind
    asset_id: str  # opaque id owned by Raster/Storage
    z_index: int = 0
    opacity: float = 1.0

    def __post_init__(self) -> None:
        require_id("layer_id", self.layer_id)
        require_id("asset_id", self.asset_id)
        if not isinstance(self.kind, LayerKind):
            raise InvalidLayerError("kind must be a LayerKind")
        if isinstance(self.z_index, bool) or not isinstance(self.z_index, int):
            raise InvalidLayerError("z_index must be an integer")
        if isinstance(self.opacity, bool) or not isinstance(self.opacity, (int, float)):
            raise InvalidLayerError("opacity must be a number")
        if not math.isfinite(self.opacity) or not 0.0 <= self.opacity <= 1.0:
            raise InvalidLayerError("opacity must be finite and within [0, 1]")
        if self.kind is LayerKind.BASE and (self.z_index != 0 or self.opacity != 1.0):
            raise InvalidLayerError("base layer must have z_index 0 and opacity 1")
        if self.kind is LayerKind.OVERLAY and self.z_index < 1:
            raise InvalidLayerError("overlay z_index must be >= 1")


@dataclass(frozen=True, slots=True)
class Scene:
    scope: Scope
    scene_id: str
    name: str
    base: LayerReference | None = None
    overlays: tuple[LayerReference, ...] = ()

    def __post_init__(self) -> None:
        require_id("scene_id", self.scene_id)
        require_id("name", self.name)
        if self.base is not None:
            self._check_member(self.base, LayerKind.BASE)
        seen = {self.base.layer_id} if self.base else set()
        for layer in self.overlays:
            self._check_member(layer, LayerKind.OVERLAY)
            if layer.layer_id in seen:
                raise SceneInvariantError(f"duplicate layer_id {layer.layer_id}")
            seen.add(layer.layer_id)
        if self.overlays and self.base is None:
            raise SceneInvariantError("orphan overlay: scene has no base layer")

    def _check_member(self, layer: LayerReference, kind: LayerKind) -> None:
        if layer.kind is not kind:
            raise SceneInvariantError(f"{layer.layer_id} is not a {kind} layer")
        if layer.scope != self.scope:
            raise ScopeMismatchError(f"layer {layer.layer_id} belongs to another scope")

    def with_base(self, base: LayerReference) -> Scene:
        return replace(self, base=base)

    def add_overlay(self, overlay: LayerReference) -> Scene:
        return replace(self, overlays=(*self.overlays, overlay))

    def remove_overlay(self, layer_id: str) -> Scene:
        remaining = tuple(o for o in self.overlays if o.layer_id != layer_id)
        if len(remaining) == len(self.overlays):
            raise SceneInvariantError(f"overlay {layer_id} not found")
        return replace(self, overlays=remaining)

    def remove_base(self) -> Scene:
        if self.overlays:
            raise SceneInvariantError("cannot remove base layer while overlays exist")
        return replace(self, base=None)


@dataclass(frozen=True, slots=True)
class Project:
    scope: Scope
    name: str
    scenes: tuple[Scene, ...] = ()
    archived_at: datetime | None = None

    def __post_init__(self) -> None:
        require_id("name", self.name)
        ids: set[str] = set()
        for scene in self.scenes:
            if scene.scope != self.scope:
                raise ScopeMismatchError(f"scene {scene.scene_id} belongs to another scope")
            if scene.scene_id in ids:
                raise SceneInvariantError(f"duplicate scene_id {scene.scene_id}")
            ids.add(scene.scene_id)

    def scene(self, scene_id: str) -> Scene:
        for scene in self.scenes:
            if scene.scene_id == scene_id:
                return scene
        raise SceneInvariantError(f"scene {scene_id} not found")

    def add_scene(self, scene: Scene) -> Project:
        return replace(self, scenes=(*self.scenes, scene))

    def replace_scene(self, scene: Scene) -> Project:
        self.scene(scene.scene_id)
        return replace(
            self,
            scenes=tuple(scene if s.scene_id == scene.scene_id else s for s in self.scenes),
        )
