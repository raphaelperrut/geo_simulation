"""Read-only endpoint for overlay XYZ tiles already cut and stored (GEO-0604).

The route never builds tiles and never reprojects: it resolves (overlay, z, x, y) in the
injected tile index, checks the stored object and redirects (307) to a short-lived signed URL.
No default index or object store exists; unconfigured bindings answer 503 (no fallback).
"""

from typing import Annotated, Any, NoReturn
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Response

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0604_cortar_overlay_em_tiles_xyz import (
    TILE_CACHE_CONTROL,
    TILE_MEDIA_TYPE,
    TILE_RESPONSES,
    TILE_URL_TTL_SECONDS,
)
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import (
    OverlayScope,
    OverlayTileIndex,
    StagedTile,
)
from contexts.raster.domain.geospatial_reference import (
    OverlayTileConflictError,
    OverlayTileStorageUnavailableError,
    OverlayTilingError,
    TileAddressError,
)
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectConflictError,
    ObjectNotFoundError,
    ObjectStoreError,
    ObjectStorePort,
)
from contexts.storage.domain.object_key_policy import InvalidObjectKeyError, parse_uri

router = APIRouter(
    prefix="/projects/{project_id}/overlays/{overlay_id}/tiles", tags=["overlay-tiles"]
)
_SHA256_HEX = frozenset("0123456789abcdef")


def _unavailable() -> NoReturn:
    """Single mapping point for an index/storage that is unconfigured or failing."""
    raise HTTPException(status_code=503)


def get_overlay_tile_index() -> OverlayTileIndex:
    """Binding point. No default backend: production must override it explicitly."""
    _unavailable()


def get_tile_object_store() -> ObjectStorePort:
    """Binding point. No default backend: production must override it explicitly."""
    _unavailable()


class ObjectStoreTileWriter:
    """Adapts ObjectStorePort to the raster write port, translating errors in one place."""

    def __init__(self, store: ObjectStorePort) -> None:
        self._store = store

    def put_staged(self, tenant_id: UUID, data: bytes, **kwargs: Any) -> StagedTile:
        try:
            return self._store.put_staged(tenant_id, data, **kwargs)
        except (IntegrityError, ObjectConflictError) as exc:
            raise OverlayTileConflictError("tile key already holds different content") from exc
        except ObjectStoreError as exc:
            raise OverlayTileStorageUnavailableError("object store failure") from exc

    def promote(self, staged: Any, *, expected_sha256: str) -> str:
        try:
            return self._store.promote(staged, expected_sha256=expected_sha256)
        except (IntegrityError, ObjectConflictError) as exc:
            raise OverlayTileConflictError("tile already promoted with other content") from exc
        except ObjectStoreError as exc:
            raise OverlayTileStorageUnavailableError("object store failure") from exc


def _scope(
    project_id: UUID,
    tenant: Annotated[str, Depends(get_tenant)],
    principal: Annotated[Principal, Depends(get_principal)],
) -> OverlayScope:
    try:
        tenant_id = UUID(tenant)
    except ValueError:
        raise HTTPException(status_code=404) from None
    return OverlayScope(tenant_id, principal.organization_id, project_id)


Scope = Annotated[OverlayScope, Depends(_scope)]


def _matches(if_none_match: str | None, etag: str) -> bool:
    if if_none_match is None:
        return False
    tokens = [t.strip().removeprefix("W/") for t in if_none_match.split(",")]
    return "*" in tokens or etag in tokens


@router.get(
    "/{z}/{x}/{y}.png",
    response_class=Response,
    response_model=None,
    status_code=307,
    responses=TILE_RESPONSES,
)
def get_overlay_tile(
    overlay_id: UUID,
    z: int,
    x: int,
    y: int,
    scope: Scope,
    index: Annotated[OverlayTileIndex, Depends(get_overlay_tile_index)],
    store: Annotated[ObjectStorePort, Depends(get_tile_object_store)],
    if_none_match: Annotated[str | None, Header()] = None,
) -> Response:
    try:
        address = TileAddress(z, x, y)  # canonical, validated integers
    except TileAddressError:
        raise HTTPException(status_code=400) from None
    try:
        entry = index.lookup(scope, overlay_id, address)
        if entry is None:  # omitted, never cut and out-of-scope are indistinguishable
            raise HTTPException(status_code=404)
        try:
            parse_uri(entry.storage_uri, scope.tenant_id)
        except InvalidObjectKeyError:
            raise HTTPException(status_code=404) from None
        info = store.head(scope.tenant_id, entry.storage_uri)
        if (
            info.media_type != TILE_MEDIA_TYPE
            or info.sha256 != entry.sha256
            or len(info.sha256) != 64
            or not set(info.sha256) <= _SHA256_HEX
        ):
            _unavailable()  # index and stored object disagree: never serve or cache it
        etag = f'"{info.sha256}"'
        headers = {"ETag": etag, "Cache-Control": TILE_CACHE_CONTROL}
        if _matches(if_none_match, etag):
            return Response(status_code=304, headers=headers)
        url = store.get_signed_url(scope.tenant_id, entry.storage_uri, TILE_URL_TTL_SECONDS)
    except ObjectNotFoundError:
        raise HTTPException(status_code=404) from None
    except (ObjectStoreError, OverlayTilingError):
        _unavailable()
    return Response(status_code=307, headers={**headers, "Location": url})
