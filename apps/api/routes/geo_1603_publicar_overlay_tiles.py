"""Publish an overlay and read a local tile only through its short-lived signed URL."""

import hmac
from time import time
from typing import Annotated, NoReturn
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.routes.geo_0604_cortar_overlay_em_tiles_xyz import _scope
from apps.api.schemas.geo_0604_cortar_overlay_em_tiles_xyz import TILE_URL_TTL_SECONDS
from apps.api.schemas.geo_1603_publicar_overlay_tiles import (
    PublishedOverlayBody,
    PublishOverlayBody,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import (
    InvalidOverlayError,
    PublicationBusyError,
    PublicationNotFoundError,
    PublicationScope,
    PublicationUnavailableError,
    PublishOverlay,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import OverlayScope
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.application.ports import ObjectStoreError

router = APIRouter(tags=["overlay-publication"])
# GEO-0604 emits only 256x256 RGBA PNGs.
MAX_TILE_BYTES = 2 * 256 * 256 * 4

Tenant = Annotated[str, Depends(get_tenant)]
Actor = Annotated[Principal, Depends(get_principal)]


def local_tenant_id(slug: str) -> UUID:
    if slug not in {"dev-local", "local"}:
        raise HTTPException(404)
    # GEO-0901 / GEO-0903 already use this stable tenant identity for local jobs and artifacts.
    return derive_uuid7("tenant", slug)


def local_tile_scope(project_id: UUID, tenant: Tenant, principal: Actor) -> OverlayScope:
    if tenant in {"dev-local", "local"}:
        return OverlayScope(local_tenant_id(tenant), principal.organization_id, project_id)
    return _scope(project_id, tenant, principal)


def get_publisher() -> PublishOverlay:
    raise HTTPException(503)


def get_signed_tile_store() -> LocalDiskObjectStore:
    raise HTTPException(503)


def get_reload_signer() -> bytes:
    raise HTTPException(503)


@router.post("/overlays/{overlay_id}/publish", response_model=PublishedOverlayBody)
def publish_overlay(
    overlay_id: UUID,
    body: PublishOverlayBody,
    tenant: Tenant,
    actor: Actor,
    publisher: Annotated[PublishOverlay, Depends(get_publisher)],
    key: Annotated[bytes, Depends(get_reload_signer)],
    response: Response,
) -> PublishedOverlayBody:
    tenant_id = local_tenant_id(tenant)
    scope = PublicationScope(tenant_id, actor.organization_id, body.project_id, actor.principal_id)
    try:
        event = publisher.publish(scope, overlay_id)
    except PublicationNotFoundError:
        raise HTTPException(404) from None
    except PublicationBusyError:
        raise HTTPException(429, headers={"Retry-After": "1"}) from None
    except InvalidOverlayError:
        raise HTTPException(422) from None
    except PublicationUnavailableError:
        raise HTTPException(503) from None
    expires = int(time()) + TILE_URL_TTL_SECONDS
    proof = hmac.digest(
        key,
        f"reload-v1\n{tenant_id}\n{event.tileset_id}\n{event.version}\n{expires}".encode(),
        "sha256",
    ).hex()
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["ETag"] = f'"{event.version}"'
    return PublishedOverlayBody(
        tileset_id=event.tileset_id,
        asset_id=event.asset_id,
        project_id=event.project_id,
        run_id=event.run_id,
        url=f"/api/v1/projects/{event.project_id}/overlays/{event.asset_id}/tiles/{{z}}/{{x}}/{{y}}.png",
        version=event.version,
        max_zoom=event.max_zoom,
        reload_token=f"{expires}.{proof}",
    )


def _hidden() -> NoReturn:
    raise HTTPException(404)


@router.get("/overlay-tile-content", response_class=Response)
def read_signed_tile(
    tenant: Tenant,
    store: Annotated[LocalDiskObjectStore, Depends(get_signed_tile_store)],
    token: str = "",
) -> Response:
    try:
        tenant_id = local_tenant_id(tenant)
        uri = store.resolve_signed_uri(tenant_id, token)
        info = store.head(tenant_id, uri)
        if info.media_type != "image/png":
            _hidden()
        data = store.read_object(tenant_id, uri, MAX_TILE_BYTES)
    except ObjectStoreError:
        _hidden()
    return Response(
        data,
        media_type="image/png",
        headers={
            "ETag": f'"{info.sha256}"',
            "Cache-Control": "private, no-store",
            "Referrer-Policy": "no-referrer",
        },
    )
