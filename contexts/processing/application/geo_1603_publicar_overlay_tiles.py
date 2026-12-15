"""Processing owns the publication lifecycle. Raster and Storage enter through local ports."""

from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID


class PublicationState(StrEnum):
    CREATED = "CREATED"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"


class PublicationNotFoundError(Exception):
    pass


class PublicationBusyError(Exception):
    pass


class InvalidOverlayError(Exception):
    pass


class PublicationUnavailableError(Exception):
    pass


@dataclass(frozen=True)
class PublicationScope:
    tenant_id: UUID
    organization_id: str
    project_id: UUID
    actor_id: str


@dataclass(frozen=True)
class SourceOverlay:
    asset_id: UUID
    sha256: str
    producer_id: UUID


@dataclass(frozen=True)
class RasterMetadata:
    crs: str
    transform: tuple[float, ...]
    bounds: tuple[float, float, float, float]
    nodata: float | None
    max_zoom: int


@dataclass(frozen=True)
class Tile:
    z: int
    x: int
    y: int
    storage_uri: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class PublicationRequest:
    tileset_id: UUID
    scope: PublicationScope
    asset_id: UUID
    state: PublicationState
    run_id: UUID
    correlation_id: UUID


@dataclass(frozen=True)
class TileSetPublished:
    tileset_id: UUID
    asset_id: UUID
    project_id: UUID
    run_id: UUID
    version: str
    max_zoom: int


class RasterTiler(Protocol):
    def cut(self, cog: bytes) -> tuple[RasterMetadata, Iterable[tuple[int, int, int, bytes]]]: ...


class StorageRegistry(Protocol):
    def source(self, scope: PublicationScope, asset_id: UUID) -> SourceOverlay | None: ...

    def read(self, scope: PublicationScope, source: SourceOverlay) -> bytes: ...

    def put_tile(
        self, scope: PublicationScope, png: bytes, reserve: Callable[[str], None]
    ) -> tuple[str, str]: ...

    def delete(self, scope: PublicationScope, uri: str) -> None: ...


class PublicationTransaction(Protocol):
    def existing(self, asset_id: UUID) -> TileSetPublished | None: ...

    def abandoned(self) -> Iterable[tuple[PublicationRequest, tuple[str, ...]]]: ...

    def create(self, source: SourceOverlay) -> PublicationRequest: ...

    def start(self, request: PublicationRequest) -> PublicationRequest: ...

    def reserve(self, request: PublicationRequest, uri: str) -> None: ...

    def finish(
        self, request: PublicationRequest, metadata: RasterMetadata, tiles: list[Tile]
    ) -> TileSetPublished: ...

    def pending_cleanup(self, request: PublicationRequest) -> tuple[str, ...] | None: ...

    def fail(self, request: PublicationRequest) -> None: ...


class Publications(Protocol):
    def lock(self, scope: PublicationScope) -> AbstractContextManager[PublicationTransaction]: ...


class PublishOverlay:
    def __init__(
        self, publications: Publications, storage: StorageRegistry, raster: RasterTiler
    ) -> None:
        self._publications = publications
        self._storage = storage
        self._raster = raster

    def _clean(
        self, tx: PublicationTransaction, request: PublicationRequest, uris: tuple[str, ...]
    ) -> None:
        for uri in uris:
            self._storage.delete(request.scope, uri)
        tx.fail(request)

    def publish(self, scope: PublicationScope, asset_id: UUID) -> TileSetPublished:
        source = self._storage.source(scope, asset_id)
        if source is None:
            raise PublicationNotFoundError()
        with self._publications.lock(scope) as tx:
            for abandoned, uris in tx.abandoned():
                self._clean(tx, abandoned, uris)
            existing = tx.existing(asset_id)
            if existing is not None:
                return existing
            request = tx.create(source)
            try:
                request = tx.start(request)
                metadata, pngs = self._raster.cut(self._storage.read(scope, source))
                tiles = []
                for z, x, y, png in pngs:
                    uri, digest = self._storage.put_tile(
                        scope, png, lambda uri: tx.reserve(request, uri)
                    )
                    tiles.append(Tile(z, x, y, uri, digest, len(png)))
                return tx.finish(request, metadata, tiles)
            except Exception:
                # Re-read committed state before compensating, including a lost commit response.
                pending = tx.pending_cleanup(request)
                if pending is not None:
                    self._clean(tx, request, pending)
                raise
