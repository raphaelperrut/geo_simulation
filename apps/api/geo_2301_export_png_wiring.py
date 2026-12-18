"""GEO-2301 adapters: AOI-cache base, published-overlay tiles and the source-policy gate.

Every read is scoped by the authenticated tenant/organization/project (never by the request
body). ``url_template`` is only a cache-key input and is never opened as a path or URL.
"""

import hashlib
import warnings
from collections.abc import Callable
from typing import Final, Protocol
from uuid import UUID

import numpy as np
from rasterio.enums import ColorInterp  # type: ignore[import-untyped]
from rasterio.errors import NotGeoreferencedWarning  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]

from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresPublications,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import Tile
from contexts.processing.application.geo_2301_export_png_composto import (
    BaseSource,
    BaseUnavailableError,
    ExportLimitError,
    ExportNotAllowedError,
    GridPlan,
    InvalidExportRequestError,
    LayerRef,
    OverlayUnavailableError,
    Pixels,
    PolicyOutcome,
)
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    TILE_SIZE,
    TileAddress,
)
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    _copy_tile,  # pyright: ignore[reportPrivateUsage]
    _pixel_window,  # pyright: ignore[reportPrivateUsage]
)
from contexts.raster.application.geo_0701_cache_aoi import Clock, plan_aoi_tiles
from contexts.raster.application.geo_0901_mosaico_do_cache import (
    MosaicTileStore,
    TileDecoder,
    build_mosaic,
)
from contexts.raster.domain.geo_0701_cache_aoi import (
    AoiRequest,
    AoiTooLargeError,
    InvalidAoiError,
)
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicCacheReadError,
    MosaicIncompleteError,
    MosaicPolicyDeniedError,
    MosaicTooLargeError,
)
from contexts.storage.application.geo_0901_leitura_de_objeto import ObjectReadPort
from contexts.storage.application.ports import ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import DatabaseError

# GEO-0604 emits only 256x256 RGBA PNGs.
MAX_OVERLAY_TILE_BYTES: Final = 2 * TILE_SIZE * TILE_SIZE * 4
MAX_OVERLAY_TOTAL_BYTES: Final = 256 * 1024 * 1024
_SHA256_HEX: Final = frozenset("0123456789abcdef")


class AttestationLookup(Protocol):
    def __call__(
        self, tenant: str, project: str, source_id: str, provider_policy_id: str | None
    ) -> LicenseAttestation | None: ...


def no_attestation(
    tenant: str, project: str, source_id: str, provider_policy_id: str | None
) -> LicenseAttestation | None:
    return None  # no attestation store exists yet: fail-closed


class CatalogExportPolicy:
    """``can_export_composite`` through the single SourcePolicyCatalog; default DENY."""

    def __init__(
        self,
        catalog: SourcePolicyCatalog,
        clock: Clock,
        *,
        tenant: str,
        project: str,
        principal_id: str,
        lookup: AttestationLookup = no_attestation,
    ) -> None:
        self._catalog, self._clock, self._lookup = catalog, clock, lookup
        self._tenant, self._project, self._principal = tenant, project, principal_id

    def decide(self, source: BaseSource) -> PolicyOutcome:
        policy = self._catalog.resolve(source.provider_policy_id)
        if policy is None:
            return PolicyOutcome(False, "DENIED", "unknown")
        try:
            attestation = self._lookup(
                self._tenant, self._project, source.source_id, source.provider_policy_id
            )
            decision = self._catalog.decide(
                source.provider_policy_id,
                "can_export_composite",
                self._clock.now(),
                attestation=attestation,
                authenticated_principal_id=self._principal,
                authorized_project_id=self._project,
                source_id=source.source_id,
                expected_text_hash=source.license_text_hash,
            )
        except Exception:
            decision = "DENY"
        version = policy.policy_version
        if decision == "ALLOW":
            kind = "ALLOWED_BY_ATTESTATION" if policy.required_attestation else "ALLOWED_BY_POLICY"
            return PolicyOutcome(True, kind, version)
        # The Owner exception is server configuration (provenance) over a policy that declares
        # it and requires attestation; it never turns a default into ALLOW.
        if (
            source.owner_exception
            and policy.owner_exception
            and policy.required_attestation
            and policy.default_decision != "ALLOW"
        ):
            return PolicyOutcome(True, "ALLOWED_BY_OWNER_EXCEPTION", version)
        return PolicyOutcome(False, "DENIED", version)


class OverlayTileSource(Protocol):
    def is_published(self, asset_id: UUID) -> bool: ...

    def lookup(self, asset_id: UUID, address: TileAddress) -> Tile | None: ...

    def read(self, tile: Tile) -> bytes: ...


class RasterioRgbaDecoder:
    def decode(self, content: bytes) -> bytes:
        """256x256 row-major interleaved uint8 RGBA from a published overlay tile."""
        if not content.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidTileError("overlay tile is not a PNG")
        try:
            with MemoryFile(content) as memory, warnings.catch_warnings():
                warnings.simplefilter("ignore", NotGeoreferencedWarning)
                with memory.open(driver="PNG") as tile:
                    if (
                        (tile.width, tile.height) != (TILE_SIZE, TILE_SIZE)
                        or tile.count != 4
                        or any(dtype != "uint8" for dtype in tile.dtypes)
                        or tile.colorinterp[0] == ColorInterp.palette
                    ):
                        raise InvalidTileError("overlay tile has an invalid layout")
                    return np.asarray(tile.read()).transpose(1, 2, 0).tobytes()
        except InvalidTileError:
            raise
        except Exception:
            raise InvalidTileError("overlay tile could not be decoded") from None


class AoiExportPorts:
    """Base from the project's AOI cache and overlays from the published tile sets."""

    def __init__(
        self,
        *,
        tenant: str,
        project: str,
        source: BaseSource,
        url_template: str,
        store: MosaicTileStore,
        decoder: TileDecoder,
        clock: Clock,
        catalog: SourcePolicyCatalog,
        overlays: OverlayTileSource,
        rgba: Callable[[bytes], bytes],
    ) -> None:
        self._tenant, self._project, self._source = tenant, project, source
        self._template, self._store, self._decoder = url_template, store, decoder
        self._clock, self._catalog, self._overlays, self._rgba = clock, catalog, overlays, rgba
        self._bbox: tuple[float, float, float, float] | None = None
        self._zoom = 0
        self._tiles: tuple[TileAddress, ...] = ()
        self._window = (0, 0, 0, 0)
        self._read_bytes = 0

    def plan(self, bbox: tuple[float, float, float, float], zoom: int) -> GridPlan:
        try:
            request = AoiRequest(self._tenant, self._project, self._source.source_id, bbox, zoom)
            self._tiles = plan_aoi_tiles(request).tiles
            self._window = _pixel_window(request.bbox, zoom)
        except AoiTooLargeError:
            raise ExportLimitError("export exceeds the tile limit") from None
        except (InvalidAoiError, OverflowError, ValueError):
            raise InvalidExportRequestError("invalid bbox or zoom") from None
        self._bbox, self._zoom = request.bbox, zoom
        x0, y0, x1, y1 = self._window
        return GridPlan(len(self._tiles), x1 - x0, y1 - y0)

    def source(self) -> BaseSource:
        return self._source

    def read_base(self, plan: GridPlan) -> Pixels:
        if self._bbox is None:
            raise BaseUnavailableError("export grid was not planned")
        source = self._source
        try:
            mosaic = build_mosaic(
                self._tenant,
                self._project,
                source.source_id,
                self._bbox,
                self._zoom,
                store=self._store,
                decoder=self._decoder,
                clock=self._clock,
                url_template=self._template,
                catalog=self._catalog,
                provider_policy_id=source.provider_policy_id,
                owner_exception_source_ids=(
                    frozenset({source.source_id}) if source.owner_exception else frozenset()
                ),
            )
        except MosaicTooLargeError:
            raise ExportLimitError("export exceeds the pixel budget") from None
        except MosaicPolicyDeniedError:
            raise ExportNotAllowedError(source.source_id) from None
        except (MosaicIncompleteError, InvalidTileError, MosaicCacheReadError, InvalidAoiError):
            raise BaseUnavailableError("base tiles are unavailable") from None
        return np.frombuffer(mosaic.pixels, dtype=np.uint8).reshape(
            mosaic.height, mosaic.width, mosaic.bands
        )

    def read_overlay(self, layer: LayerRef, plan: GridPlan) -> Pixels:
        try:
            asset = UUID(layer.overlay_id) if layer.overlay_id else None
        except ValueError:
            asset = None
        if asset is None:
            raise OverlayUnavailableError("layer has no published overlay")
        out = bytearray(plan.width * plan.height * 4)
        try:
            if not self._overlays.is_published(asset):
                raise OverlayUnavailableError("overlay is not published")
            for address in self._tiles:
                tile = self._overlays.lookup(asset, address)
                if tile is None:  # outside the overlay extent: transparent
                    continue
                data = self._checked(tile)
                _copy_tile(out, self._rgba(data), address, self._window, 4)
        except OverlayUnavailableError:
            raise
        except (ObjectStoreError, InvalidTileError, DatabaseError, OSError, ValueError):
            raise OverlayUnavailableError("overlay tiles are unavailable") from None
        return np.frombuffer(bytes(out), dtype=np.uint8).reshape(plan.height, plan.width, 4)

    def _checked(self, tile: Tile) -> bytes:
        if (
            len(tile.sha256) != 64
            or not set(tile.sha256) <= _SHA256_HEX
            or not 0 < tile.size_bytes <= MAX_OVERLAY_TILE_BYTES
        ):
            raise OverlayUnavailableError("overlay tile index entry is invalid")
        self._read_bytes += tile.size_bytes
        if self._read_bytes > MAX_OVERLAY_TOTAL_BYTES:
            raise ExportLimitError("overlay bytes exceed the export budget")
        data = self._overlays.read(tile)
        if len(data) != tile.size_bytes or hashlib.sha256(data).hexdigest() != tile.sha256:
            raise OverlayUnavailableError("overlay tile does not match its manifest")
        return data


class PostgresOverlayTiles:
    """Published tile sets of ONE project, read through the bounded O_NOFOLLOW object store."""

    def __init__(
        self,
        publications: PostgresPublications,
        store: ObjectReadPort,
        *,
        tenant_id: UUID,
        organization_id: str,
        project_id: UUID,
    ) -> None:
        self._publications, self._store = publications, store
        self._tenant_id, self._organization_id, self._project_id = (
            tenant_id,
            organization_id,
            project_id,
        )

    def is_published(self, asset_id: UUID) -> bool:
        return self._publications.is_published(
            self._tenant_id, self._organization_id, self._project_id, asset_id
        )

    def lookup(self, asset_id: UUID, address: TileAddress) -> Tile | None:
        return self._publications.lookup(
            self._tenant_id,
            self._organization_id,
            self._project_id,
            asset_id,
            f"{address.z}/{address.x}/{address.y}",
        )

    def read(self, tile: Tile) -> bytes:
        return self._store.read_object(self._tenant_id, tile.storage_uri, MAX_OVERLAY_TILE_BYTES)
