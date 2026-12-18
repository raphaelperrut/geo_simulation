"""GEO-2301: composite PNG export of a project (base + active server overlays + source notice).

The body is the scenario ``base_ref``. Tenant, organization and project always come from the
authenticated scope; the overlays come only from the server-side edit history. Nothing is
written to disk: the PNG is built in memory and returned directly.
"""

from pathlib import Path
from typing import Annotated, Any, cast
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, Response

from apps.api.geo_2301_export_png_wiring import (
    MAX_OVERLAY_TILE_BYTES,
    AoiExportPorts,
    CatalogExportPolicy,
    PostgresOverlayTiles,
    RasterioRgbaDecoder,
)
from apps.api.routes.geo_0204_endpoints_de_projeto import AuthenticatedPrincipal, Tenant
from apps.api.routes.geo_0489_cenario import (
    Identifier,
    ScenarioBase,
    _layers,  # pyright: ignore[reportPrivateUsage]
)
from apps.api.routes.geo_0701_cache_aoi import SystemClock, get_aoi_cache_service
from apps.api.routes.geo_0901_artefatos import _configured_artifact_root
from apps.api.routes.geo_1702_undo import edit_commands
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import HistoryError
from contexts.editing.adapters.persistence.geo_1702_undo import ProjectAccessDenied
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresPublications,
)
from contexts.processing.application.geo_2301_export_png_composto import (
    BaseSource,
    BaseUnavailableError,
    ExportError,
    ExportNotAllowedError,
    LayerRef,
    export_composite_png,
)
from contexts.projects.adapters.persistence.geo_0489_cenario import SnapshotTooLarge
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope
from contexts.raster.adapters.geo_0901_decodificador_de_tiles import RasterioTileDecoder
from contexts.raster.application.geo_0901_mosaico_do_cache import MosaicTileStore
from contexts.raster.domain.geo_0701_cache_aoi import MAX_RPS
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    DatabaseError,
    TenantResolver,
)

router = APIRouter(prefix="/projects", tags=["exports"])
PATH = "/{project_id}/exports/png"
PROBLEM = "application/problem+json"
_LIMITS = StorageLimits(
    default_max_bytes=MAX_OVERLAY_TILE_BYTES, allowed_media_types=frozenset({"image/png"})
)
Root = Annotated[Path, Depends(_configured_artifact_root)]

RESPONSES: dict[int | str, dict[str, Any]] = {
    200: {
        "description": "Composite PNG (base + active overlays + source notice).",
        "content": {"image/png": {"schema": {"type": "string", "format": "binary"}}},
        "headers": {
            "X-Content-SHA256": {
                "description": "SHA-256 of the exact response body.",
                "schema": {"type": "string"},
            }
        },
    },
    403: {"description": "EXPORT_NOT_ALLOWED_BY_SOURCE_POLICY (no pixels)."},
    404: {"description": "Project not found in the authenticated scope."},
    409: {"description": "Archived project, base or overlay unavailable."},
    422: {"description": "Invalid base_ref or tile/pixel limit exceeded."},
    503: {"description": "Cache, database or storage unavailable."},
}


def _problem(error: ExportError) -> JSONResponse:
    body: dict[str, object] = {
        "type": f"urn:geosim:problem:v1:{error.code.lower()}",
        "status": error.status,
        "code": error.code,
        "title": error.code,
        "correlation_id": f"cor_{uuid4().hex}",
    }
    if isinstance(error, ExportNotAllowedError):
        body["source_id"] = error.source_id
    return JSONResponse(body, status_code=error.status, media_type=PROBLEM)


def _check_project(commands_db: Any, scope: Scope) -> None:
    row = commands_db.execute(
        "SELECT archived_at FROM project WHERE project_id=%s AND tenant_id=%s "
        "AND organization_id=%s",
        (scope.project_id, scope.tenant_id, scope.organization_id),
    ).fetchone()
    if row is None:
        raise HTTPException(404)
    if row[0] is not None:
        raise HTTPException(409)


@router.post(PATH, response_class=Response, responses=RESPONSES)
def export_png(
    project_id: Identifier,
    body: ScenarioBase,
    request: Request,
    tenant: Tenant,
    principal: AuthenticatedPrincipal,
    root: Root,
) -> Response:
    scope = Scope(tenant, principal.organization_id, str(UUID(project_id)))
    if body.preload_id is None:
        raise HTTPException(422)
    commands = edit_commands(
        tenant, principal, local=getattr(request.state, "dev_local_auth", False)
    )
    try:
        with commands.transactions.transaction("local") as db:
            _check_project(db, scope)  # anti-IDOR: before any other I/O
        layers = _layers(commands, scope)
    except ProjectAccessDenied:
        raise HTTPException(404) from None
    except HistoryError:
        raise HTTPException(409) from None
    except SnapshotTooLarge:
        raise HTTPException(422) from None
    except DatabaseError:
        raise HTTPException(503) from None

    service = get_aoi_cache_service()
    job = service.get(scope.tenant_id, scope.project_id, body.preload_id)
    if job is None or job.status != "complete" or job.provenance is None:
        return _problem(BaseUnavailableError("export base is not in the AOI cache"))
    provenance = job.provenance
    source = BaseSource(
        provenance.source_id,
        provenance.source_id,
        provenance.provider_policy_id,
        provenance.owner_exception,
        provenance.license_text_hash,
    )
    clock = SystemClock()
    catalog = SourcePolicyCatalog.default()
    ports = AoiExportPorts(
        tenant=scope.tenant_id,
        project=scope.project_id,
        source=source,
        url_template=provenance.url_template,
        store=cast(MosaicTileStore, service.store),  # DiskTileCacheStore
        decoder=RasterioTileDecoder(),
        clock=clock,
        catalog=catalog,
        overlays=PostgresOverlayTiles(
            PostgresPublications(ConnectionFactory(TenantResolver()), MAX_RPS),
            LocalDiskObjectStore(root, _LIMITS),
            tenant_id=commands.tenant_id,
            organization_id=principal.organization_id,
            project_id=UUID(scope.project_id),
        ),
        rgba=RasterioRgbaDecoder().decode,
    )
    policy = CatalogExportPolicy(
        catalog,
        clock,
        tenant=scope.tenant_id,
        project=scope.project_id,
        principal_id=principal.principal_id,
    )
    refs = [
        LayerRef(str(layer["revision_id"]), int(layer["layer_order"]), _overlay(layer))
        for layer in layers
    ]
    try:
        result = export_composite_png(
            project_id=scope.project_id,
            bbox=body.bbox,
            zoom=body.zoom,
            layers=refs,
            ports=ports,
            policy=policy,
        )
    except ExportError as error:
        return _problem(error)
    except DatabaseError:
        raise HTTPException(503) from None
    return Response(
        result.png,
        media_type="image/png",
        headers={
            "Content-Disposition": f'attachment; filename="export-{scope.project_id}.png"',
            "X-Content-SHA256": result.sha256,
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


def _overlay(layer: dict[str, Any]) -> str | None:
    value = layer.get("overlay_id")
    return str(value) if value else None
