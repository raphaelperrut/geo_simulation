"""GEO-0101 invariant, base/overlay separation and cross-tenant tests."""

import json
import math
from pathlib import Path

import pytest

from contexts.projects.adapters.geo_0101_modelar_project_scene_e_layer import (
    InMemoryProjectRepository,
)
from contexts.projects.application.geo_0101_modelar_project_scene_e_layer import (
    CrossTenantAccessError,
    ProjectNotFoundError,
    ProjectService,
)
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import (
    InvalidIdentifierError,
    InvalidLayerError,
    LayerKind,
    LayerReference,
    Project,
    Scene,
    SceneInvariantError,
    Scope,
    ScopeMismatchError,
)

pytestmark = pytest.mark.geo

A = Scope("tenant-a", "org-a", "proj-1")
B = Scope("tenant-b", "org-b", "proj-1")
CONTRACT = (
    Path(__file__).parents[3]
    / "platform/geo-primitives/contracts/geo_0101_modelar_project_scene_e_layer.json"
)


def base(scope: Scope = A) -> LayerReference:
    return LayerReference(scope, "base-1", LayerKind.BASE, "asset-base")


def overlay(layer_id: str = "ov-1", z: int = 1, scope: Scope = A) -> LayerReference:
    return LayerReference(scope, layer_id, LayerKind.OVERLAY, "asset-" + layer_id, z, 0.5)


def test_entities_created_with_scope() -> None:
    scene = Scene(A, "s1", "Cena").with_base(base()).add_overlay(overlay())
    project = Project(A, "Projeto").add_scene(scene)
    assert project.scene("s1").base == base()
    assert project.scope == scene.scope == scene.base.scope == A  # type: ignore[union-attr]


def test_scene_without_layer_is_valid_and_empty() -> None:
    scene = Scene(A, "s1", "Cena")
    assert scene.base is None and scene.overlays == ()


def test_base_valid_without_overlay() -> None:
    assert Scene(A, "s1", "Cena", base=base()).overlays == ()


def test_overlay_does_not_mutate_base() -> None:
    original = Scene(A, "s1", "Cena", base=base())
    edited = original.add_overlay(overlay())
    assert edited.base is original.base and original.overlays == ()
    reverted = edited.remove_overlay("ov-1")
    assert reverted == original and reverted.base == base()


def test_orphan_overlay_rejected() -> None:
    with pytest.raises(SceneInvariantError):
        Scene(A, "s1", "Cena").add_overlay(overlay())


def test_cannot_remove_base_with_overlay() -> None:
    scene = Scene(A, "s1", "Cena", base=base(), overlays=(overlay(),))
    with pytest.raises(SceneInvariantError):
        scene.remove_base()
    assert scene.remove_overlay("ov-1").remove_base().base is None


def test_kind_separation_enforced() -> None:
    with pytest.raises(SceneInvariantError):
        Scene(A, "s1", "Cena", base=overlay())
    with pytest.raises(SceneInvariantError):
        Scene(A, "s1", "Cena", base=base(), overlays=(base(),))


def test_duplicate_ids_rejected() -> None:
    with pytest.raises(SceneInvariantError):
        Scene(A, "s1", "Cena", base=base(), overlays=(overlay("base-1"),))
    scene = Scene(A, "s1", "Cena")
    with pytest.raises(SceneInvariantError):
        Project(A, "P", (scene, scene))
    with pytest.raises(SceneInvariantError):
        Scene(A, "s1", "Cena", base=base()).remove_overlay("missing")


@pytest.mark.parametrize("bad", ["", " ", "\t", None, 0, " x"])
def test_empty_or_null_ids_rejected(bad: object) -> None:
    with pytest.raises(InvalidIdentifierError):
        Scope(bad, "o", "p")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Scope("t", bad, "p")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Scope("t", "o", bad)  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        LayerReference(A, bad, LayerKind.BASE, "a")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        LayerReference(A, "l", LayerKind.BASE, bad)  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Scene(A, bad, "n")  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        Project(A, bad)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "opacity", [math.nan, math.inf, -math.inf, -1e-300, 1.0000001, 1e308, -1e308, True, "1"]
)
def test_extreme_opacity_rejected(opacity: object) -> None:
    with pytest.raises(InvalidLayerError):
        LayerReference(A, "o", LayerKind.OVERLAY, "a", 1, opacity)  # type: ignore[arg-type]


@pytest.mark.parametrize("z", [0, -1, -(2**63), True, 1.5])
def test_invalid_overlay_z_rejected(z: object) -> None:
    with pytest.raises(InvalidLayerError):
        LayerReference(A, "o", LayerKind.OVERLAY, "a", z, 1.0)  # type: ignore[arg-type]


def test_extreme_valid_numerics_accepted() -> None:
    assert LayerReference(A, "o", LayerKind.OVERLAY, "a", 2**63, 5e-324).z_index == 2**63
    assert LayerReference(A, "o", LayerKind.OVERLAY, "a", 1, 0.0).opacity == 0.0
    with pytest.raises(InvalidLayerError):
        LayerReference(A, "b", LayerKind.BASE, "a", 0, 0.5)


def test_layer_from_other_scope_rejected() -> None:
    with pytest.raises(ScopeMismatchError):
        Scene(A, "s1", "Cena", base=base(B))
    with pytest.raises(ScopeMismatchError):
        Project(A, "P", (Scene(B, "s1", "Cena"),))


def service() -> tuple[ProjectService, InMemoryProjectRepository]:
    repo = InMemoryProjectRepository()
    return ProjectService(repo), repo


def test_service_flow_persists_base_and_overlay_separately() -> None:
    svc, repo = service()
    svc.create_project(A, "P")
    svc.create_scene(A, "s1", "Cena")
    svc.set_base_layer(A, "s1", "base-1", "asset-base")
    svc.add_overlay(A, "s1", "ov-1", "asset-ov", 1, 0.25)
    scene = repo.get(A).scene("s1")
    assert scene.base is not None and scene.base.kind is LayerKind.BASE
    assert [o.kind for o in scene.overlays] == [LayerKind.OVERLAY]
    assert svc.remove_overlay(A, "s1", "ov-1").scene("s1").base == scene.base


def test_service_orphan_overlay_rejected() -> None:
    svc, _ = service()
    svc.create_project(A, "P")
    svc.create_scene(A, "s1", "Cena")
    with pytest.raises(SceneInvariantError):
        svc.add_overlay(A, "s1", "ov-1", "asset", 1)


def test_cross_tenant_read_denied() -> None:
    svc, repo = service()
    svc.create_project(A, "P")
    with pytest.raises(CrossTenantAccessError):
        repo.get(B)
    with pytest.raises(CrossTenantAccessError):
        svc.create_scene(B, "s1", "intruso")


def test_cross_tenant_write_denied_and_data_intact() -> None:
    svc, repo = service()
    svc.create_project(A, "P")
    with pytest.raises(CrossTenantAccessError):
        svc.create_project(B, "sobrescrita")
    with pytest.raises(CrossTenantAccessError):
        repo.save(B, Project(A, "forjado"))
    same_org_other_tenant = Scope("tenant-b", "org-a", "proj-1")
    with pytest.raises(CrossTenantAccessError):
        repo.get(same_org_other_tenant)
    assert repo.get(A).name == "P"


def test_unknown_project_not_found() -> None:
    _, repo = service()
    with pytest.raises(ProjectNotFoundError):
        repo.get(A)


def test_geo_numeric_fixture_contract_matches_domain() -> None:
    """GEO_NUMERIC_FIXTURE: contract numeric bounds equal the domain invariants."""
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    layer = contract["entities"]["LayerReference"]
    assert layer["fields"]["opacity"] == {"type": "number", "minimum": 0.0, "maximum": 1.0}
    assert layer["fields"]["z_index"]["overlay_minimum"] == 1
    for entity in contract["entities"].values():
        assert {"tenant_id", "organization_id", "project_id"} <= set(entity["fields"])
    assert contract["layer_separation"]["overlay_mutates_base"] is False
    assert contract["layer_separation"]["base_requires_overlay"] is False
    assert contract["layer_separation"]["overlay_requires_base"] is True
