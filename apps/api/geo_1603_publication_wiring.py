"""API composition for GEO-1603 and the existing GEO-0604 lookup ports."""

import os
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException

from apps.api.routes import geo_0604_cortar_overlay_em_tiles_xyz as read
from apps.api.routes import geo_1603_publicar_overlay_tiles as publish
from apps.api.routes.geo_0901_artefatos import _configured_artifact_root
from apps.api.routes.geo_0901_configurar_redis_worker import _project_exists
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresPublications,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import (
    InvalidOverlayError,
    PublicationScope,
    PublicationUnavailableError,
    PublishOverlay,
    RasterMetadata,
    SourceOverlay,
    TileSetPublished,
)
from contexts.raster.adapters.geo_1603_publicar_overlay_tiles import cut_cog
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0604_cortar_overlay_em_tiles_xyz import (
    MAX_OVERLAY_DIMENSION,
    MAX_OVERLAY_PIXELS,
    OverlayScope,
    TileEntry,
)
from contexts.raster.domain.geo_0701_cache_aoi import MAX_RPS
from contexts.raster.domain.geospatial_reference import (
    OverlayTileStorageUnavailableError,
    OverlayTilingError,
)
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0901_leitura_de_objeto import ObjectTooLargeError
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord
from contexts.storage.application.ports import ObjectNotFoundError, ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    DatabaseError,
    TenantResolver,
    TransactionManager,
)

# Match the bounded raster read used by GEO-0903/Quick Edit, with room for TIFF metadata.
_MAX_COG_BYTES = 4 * (MAX_OVERLAY_PIXELS + 2 * MAX_OVERLAY_DIMENSION + 1)
_LIMITS = StorageLimits(
    default_max_bytes=publish.MAX_TILE_BYTES, allowed_media_types=frozenset({"image/png"})
)


def _connections() -> ConnectionFactory:
    return ConnectionFactory(TenantResolver())


def _signing_key() -> bytes:
    return os.environ.get("GEO_TILE_SIGNING_KEY", "").encode()


def _configured_signing_key() -> bytes:
    key = _signing_key()
    if not key:
        raise HTTPException(503)
    return key


Root = Annotated[Path, Depends(_configured_artifact_root)]


def _tile_store(root: Root) -> LocalDiskObjectStore:
    return LocalDiskObjectStore(root, _LIMITS, signing_key=_configured_signing_key())


def _signed_store(root: Root) -> LocalDiskObjectStore:
    return LocalDiskObjectStore(root, _LIMITS, signing_key=_signing_key())


@dataclass
class PersistentTileIndex:
    publications: PostgresPublications

    def lookup(
        self, scope: OverlayScope, overlay_id: UUID, address: TileAddress
    ) -> TileEntry | None:
        try:
            tile = self.publications.lookup(
                scope.tenant_id,
                scope.organization_id,
                scope.project_id,
                overlay_id,
                f"{address.z}/{address.x}/{address.y}",
            )
        except DatabaseError as exc:
            raise OverlayTileStorageUnavailableError("tile index unavailable") from exc
        return TileEntry(address, tile.storage_uri, tile.sha256, tile.size_bytes) if tile else None


def _tile_index(_root: Root) -> PersistentTileIndex:
    return PersistentTileIndex(PostgresPublications(_connections(), MAX_RPS))


class CogRasterTiler:
    def cut(self, cog: bytes) -> tuple[RasterMetadata, Iterable[tuple[int, int, int, bytes]]]:
        grid, tiles = cut_cog(cog)
        return RasterMetadata(
            grid.crs, grid.transform, grid.bounds, grid.nodata, grid.max_zoom
        ), tiles


class JobArtifactStorage:
    def __init__(
        self,
        root: Path,
        records: JobArtifactRepository,
        project_exists: Callable[[str, str, UUID], bool],
        slug: str,
    ) -> None:
        self._root, self._records, self._project_exists, self._slug = (
            root,
            records,
            project_exists,
            slug,
        )
        self._store = LocalDiskObjectStore(root, _LIMITS)
        self._record: JobArtifactRecord | None = None

    def source(self, scope: PublicationScope, asset_id: UUID) -> SourceOverlay | None:
        if not self._project_exists(self._slug, scope.organization_id, scope.project_id):
            return None
        rows = self._records.find_project_artifacts(
            scope.tenant_id,
            scope.project_id,
            (asset_id, asset_id),
        )
        if not rows:
            return None
        record = rows[0]
        if (record.role, record.artifact_type, record.media_type) != (
            "overlay",
            "COG",
            "image/tiff",
        ):
            return None
        self._record = record
        return SourceOverlay(record.artifact_id, record.sha256, record.job_id)

    def read(self, scope: PublicationScope, source: SourceOverlay) -> bytes:
        record = self._record
        if record is None or record.artifact_id != source.asset_id:
            raise PublicationUnavailableError()
        if record.size_bytes > _MAX_COG_BYTES:
            raise InvalidOverlayError()
        try:
            data = self._store.read_object(scope.tenant_id, record.storage_uri, _MAX_COG_BYTES)
        except (ObjectNotFoundError, ObjectTooLargeError):
            raise InvalidOverlayError() from None
        if len(data) != record.size_bytes or sha256(data).hexdigest() != source.sha256:
            raise InvalidOverlayError()
        return data

    def put_tile(
        self,
        scope: PublicationScope,
        png: bytes,
        reserve: Callable[[str], None],
    ) -> tuple[str, str]:
        store = LocalDiskObjectStore(self._root, _LIMITS, reserve=reserve)
        staged = store.put_staged(
            scope.tenant_id,
            png,
            declared_media_type="image/png",
            classification="INTERNAL",
            metadata={},
        )
        uri = store.promote(staged, expected_sha256=staged.sha256)
        return uri, staged.sha256

    def delete(self, scope: PublicationScope, uri: str) -> None:
        self._store.delete(scope.tenant_id, uri)


class LocalPublishOverlay(PublishOverlay):
    def publish(self, scope: PublicationScope, asset_id: UUID) -> TileSetPublished:
        try:
            return super().publish(scope, asset_id)
        except OverlayTilingError:
            raise InvalidOverlayError() from None
        except (DatabaseError, ObjectStoreError):
            raise PublicationUnavailableError() from None


def _publisher(root: Root, tenant: publish.Tenant) -> PublishOverlay:
    connections = _connections()
    return LocalPublishOverlay(
        PostgresPublications(connections, MAX_RPS),
        JobArtifactStorage(
            root,
            JobArtifactRepository(TransactionManager(connections)),
            _project_exists,
            tenant,
        ),
        CogRasterTiler(),
    )


def configure_overlay_publication(app: FastAPI) -> None:
    app.dependency_overrides[read._scope] = publish.local_tile_scope
    app.dependency_overrides[read.get_overlay_tile_index] = _tile_index
    app.dependency_overrides[read.get_tile_object_store] = _tile_store
    app.dependency_overrides[publish.get_publisher] = _publisher
    app.dependency_overrides[publish.get_signed_tile_store] = _signed_store
    app.dependency_overrides[publish.get_reload_signer] = _configured_signing_key
