"""GEO-0489: versioned scenario references under an authenticated project."""

from typing import Annotated, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, JsonValue, model_validator

from apps.api.routes.geo_0204_endpoints_de_projeto import AuthenticatedPrincipal, Tenant
from apps.api.routes.geo_0701_cache_aoi import get_aoi_cache_service
from apps.api.routes.geo_1702_undo import edit_commands
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import HistoryError
from contexts.editing.adapters.persistence.geo_1702_undo import (
    DecisionTransaction,
    EditCommands,
    ProjectAccessDenied,
)
from contexts.projects.adapters.persistence.geo_0489_cenario import (
    MAX_BYTES,
    Payload,
    ScenarioRepository,
    SnapshotTooLarge,
    canonical,
)
from contexts.projects.adapters.persistence.project_repository import ArchivedProjectError
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope
from contexts.raster.application.geo_0701_cache_aoi import plan_aoi_tiles
from contexts.raster.domain.geo_0701_cache_aoi import AoiCacheError, AoiRequest, make_cache_key
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import DatabaseError

router = APIRouter(prefix="/projects", tags=["projects"])
PATH = "/{project_id}/scenario"
Identifier = Annotated[
    str, Field(pattern=r"^[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}$")
]
Longitude = Annotated[float, Field(strict=True, ge=-180, le=180)]
Latitude = Annotated[float, Field(strict=True, ge=-90, le=90)]


class ScenarioBase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    artifact_id: Identifier | None = None
    asset_id: Identifier | None = None
    preload_id: Annotated[str, Field(pattern=r"^[a-f0-9]{32}$")] | None = None
    bbox: tuple[Longitude, Latitude, Longitude, Latitude]
    zoom: Annotated[int, Field(strict=True, ge=0, le=30)]
    base_layer: Literal["geo-background", "geo-xyz", "geo-google-satellite"]

    @model_validator(mode="after")
    def check_reference(self) -> Self:
        if sum(x is not None for x in (self.asset_id, self.artifact_id, self.preload_id)) != 1:
            raise ValueError("Expected one base reference")
        west, south, east, north = self.bbox
        if west >= east or south >= north:
            raise ValueError("Invalid bounds")
        return self


class ScenarioView(BaseModel):
    model_config = ConfigDict(extra="forbid")
    center: tuple[Longitude, Latitude]
    zoom: Annotated[float, Field(strict=True, ge=0, le=30)]
    rotation: Longitude


class ScenarioInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    base_ref: ScenarioBase
    view: ScenarioView


class ScenarioLayer(BaseModel):
    revision_id: UUID
    layer_order: int
    model_id: str
    params: dict[str, JsonValue]
    mask_ref: str | None
    before_ref: str
    after_ref: str
    overlay_id: UUID | None
    parent_revision_id: UUID | None
    lineage: list[UUID]


class ScenarioVersion(ScenarioInput):
    version: int
    hash: str
    created_at: AwareDatetime


class SavedScenario(ScenarioVersion):
    layers: list[ScenarioLayer]


class LoadedBase(ScenarioBase):
    available: bool


class LoadedLayer(ScenarioLayer):
    available: bool


class LoadedScenario(ScenarioVersion):
    base_ref: LoadedBase
    layers: list[LoadedLayer]


def _commands(tenant: Tenant, principal: AuthenticatedPrincipal) -> EditCommands:
    return edit_commands(tenant, principal, local=tenant in {"local", "dev-local"})


Commands = Annotated[EditCommands, Depends(_commands)]


def _layers(commands: EditCommands, scope: Scope) -> list[Payload]:
    layers: list[Payload] = []

    def collect(tx: DecisionTransaction, snapshot: Payload) -> None:
        remaining = MAX_BYTES
        for item in tx.accepted_layers(snapshot):
            data = ScenarioLayer.model_validate(item).model_dump(mode="json")
            remaining -= len(canonical(data))
            if remaining < 0:
                raise SnapshotTooLarge
            layers.append(data)

    commands.project_session(
        UUID(scope.project_id),
        scope.tenant_id,
        organization_id=scope.organization_id,
        enrich=collect,
    )
    return layers


def _cached(scope: Scope, base: Payload) -> bool:
    try:
        service = get_aoi_cache_service()
        tenant, project = scope.tenant_id, scope.project_id
        job = service.get(tenant, project, base["preload_id"])
        if not job or job.status != "complete" or not job.provenance:
            return False
        source = job.provenance.source_id
        request = AoiRequest(tenant, project, source, tuple(base["bbox"]), base["zoom"])
        plan = plan_aoi_tiles(request)
        return bool(plan.count) and all(
            service.store.get_tile(
                make_cache_key(
                    tenant, project, source, request.zoom, tile, job.provenance.url_template
                )
            )
            is not None
            for tile in plan.tiles
        )
    except (HTTPException, AoiCacheError, OSError):
        return False


@router.post(PATH, response_model=SavedScenario, response_model_exclude_unset=True, status_code=201)
def save_scenario(
    project_id: Identifier,
    body: ScenarioInput,
    tenant: Tenant,
    principal: AuthenticatedPrincipal,
    commands: Commands,
) -> Payload:
    scope = Scope(tenant, principal.organization_id, str(UUID(project_id)))
    try:
        with commands.transactions.transaction("local") as db:
            repo = ScenarioRepository(db, scope, commands.tenant_id)
            result = repo.save(
                body.model_dump(mode="json", exclude_none=True), lambda: _layers(commands, scope)
            )
    except ProjectAccessDenied:
        raise HTTPException(404) from None
    except (ArchivedProjectError, HistoryError):
        raise HTTPException(409) from None
    except SnapshotTooLarge:
        raise HTTPException(422) from None
    except DatabaseError:
        raise HTTPException(503) from None
    if result is None:
        raise HTTPException(404)
    return result


@router.get(PATH, response_model=LoadedScenario, response_model_exclude_unset=True)
def load_scenario(
    project_id: Identifier, tenant: Tenant, principal: AuthenticatedPrincipal, commands: Commands
) -> Payload:
    scope = Scope(tenant, principal.organization_id, str(UUID(project_id)))
    try:
        with commands.transactions.transaction("local") as db:
            repo = ScenarioRepository(db, scope, commands.tenant_id)
            result = repo.latest(lambda base: _cached(scope, base))
    except DatabaseError:
        raise HTTPException(503) from None
    if result is None:
        raise HTTPException(404)
    return result
