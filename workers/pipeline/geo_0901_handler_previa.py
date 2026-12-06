"""Run the cached preview and publish its artifacts under the active job lease."""

from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.editing.application.geo_0901_plano_de_edicao_json import InvalidEditPlanPayloadError
from contexts.editing.domain.geo_0701_selecao_e_mascara import MaskTooLargeError
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.raster.adapters.geo_0901_decodificador_de_tiles import RasterioTileDecoder
from contexts.raster.application.geo_0701_cache_aoi import Clock
from contexts.raster.application.geo_0901_mosaico_do_cache import MosaicTileStore, TileDecoder
from contexts.raster.domain.geo_0701_cache_aoi import InvalidAoiError
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicCacheReadError,
    MosaicIncompleteError,
    MosaicPolicyDeniedError,
    MosaicTooLargeError,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactPersistenceError,
    JobArtifactRecord,
    JobArtifactValidationError,
)
from contexts.storage.application.ports import ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import DatabaseError
from workers.main import Handler, JobContext, JobFailure, StepHook
from workers.pipeline.geo_0901_config_previa import PreviewConfig, PreviewNotConfiguredError
from workers.pipeline.geo_0901_payload_da_previa import parse_preview_payload
from workers.pipeline.geo_0901_preparar_previa import EmptyPreviewMaskError, prepare_preview

PREPARE_PREVIEW_JOB_TYPE = "prepare_preview"
_PREVIEW_CHECKPOINTS = {
    "AFTER_MOSAIC": "BETWEEN_TILES",
    "AFTER_MASK": "BEFORE_COMPOSITION",
    "AFTER_OUTPUTS": "BEFORE_PUBLICATION",
}


class PreviewArtifacts(Protocol):
    def list_job_artifacts(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]: ...

    def persist_job_artifact(
        self,
        tenant_id: UUID,
        project_id: UUID,
        job_id: UUID,
        role: str,
        data: bytes,
        media_type: str,
        classification: str,
    ) -> JobArtifactRecord: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


def build_prepare_preview_handler(
    config: PreviewConfig,
    artifact_service: PreviewArtifacts,
    *,
    clock: Clock | None = None,
    cache_store: MosaicTileStore | None = None,
    decoder: TileDecoder | None = None,
) -> Handler:
    clock = clock if clock is not None else SystemClock()
    if cache_store is None:
        try:
            cache_store = DiskTileCacheStore(config.mosaic_root, clock)
        except (OSError, ValueError):
            raise PreviewNotConfiguredError() from None
    decoder = decoder if decoder is not None else RasterioTileDecoder()
    catalog = SourcePolicyCatalog.default()

    def handle(ctx: JobContext, checkpoint: StepHook) -> None:
        try:
            request = parse_preview_payload(ctx.payload)
        except InvalidEditPlanPayloadError:
            raise JobFailure("INVALID_JOB") from None
        source = config.sources.get(request.source_id)
        if source is None or derive_uuid7("tenant", request.cache_tenant) != ctx.tenant_id:
            raise JobFailure("INVALID_JOB")

        if request.source_id not in config.owner_exception_source_ids:
            try:
                allowed = (
                    catalog.decide(
                        source.provider_policy_id, "can_persist_source_pixels", clock.now()
                    )
                    == "ALLOW"
                )
            except Exception:
                allowed = False
            if not allowed:
                raise JobFailure("SOURCE_POLICY_DENIED")

        # The worker's CancelToken accepts only the Processing checkpoint vocabulary.
        def pipeline_checkpoint(name: str) -> None:
            checkpoint(_PREVIEW_CHECKPOINTS[name])

        checkpoint("BEFORE_DOWNLOAD")
        try:
            outputs = prepare_preview(
                request,
                cache_store=cache_store,
                decoder=decoder,
                clock=clock,
                url_template=source.url_template,
                catalog=catalog,
                provider_policy_id=source.provider_policy_id,
                owner_exception_source_ids=config.owner_exception_source_ids,
                phase=ctx.set_phase,
                checkpoint=pipeline_checkpoint,
            )
        except InvalidAoiError:
            raise JobFailure("INVALID_JOB") from None
        except MosaicPolicyDeniedError:
            raise JobFailure("SOURCE_POLICY_DENIED") from None
        except MosaicIncompleteError:
            raise JobFailure("AOI_CACHE_INCOMPLETE") from None
        except (MosaicTooLargeError, MaskTooLargeError):
            raise JobFailure("AOI_TOO_LARGE") from None
        except EmptyPreviewMaskError:
            raise JobFailure("EMPTY_SELECTION_MASK") from None
        except (InvalidTileError, MosaicCacheReadError):
            raise JobFailure("CACHE_UNREADABLE") from None
        except ValueError:
            # Editing's export errors inherit ValueError, which execute_job treats as input errors.
            raise JobFailure("UNEXPECTED_ERROR") from None

        ctx.set_phase("PUBLISHING")
        project_id = UUID(request.project_id)
        artifacts = (
            ("patch", outputs.mosaic_geotiff, "image/tiff"),
            ("mask", outputs.mask_png, "image/png"),
            ("output", outputs.mask_geotiff, "image/tiff"),
            ("overlay", outputs.preview_png, "image/png"),
        )
        try:
            written = {
                record.role
                for record in artifact_service.list_job_artifacts(ctx.tenant_id, ctx.job_id)
            }
        except DatabaseError:
            raise JobFailure("ARTIFACT_STORAGE_FAILED") from None
        for role, data, media_type in artifacts:
            if role in written:
                continue
            checkpoint("BEFORE_PUBLICATION")
            try:
                artifact_service.persist_job_artifact(
                    ctx.tenant_id, project_id, ctx.job_id, role, data, media_type, "RESTRICTED"
                )
            except (
                ObjectStoreError,
                JobArtifactPersistenceError,
                JobArtifactValidationError,
                DatabaseError,
                OSError,
            ):
                raise JobFailure("ARTIFACT_STORAGE_FAILED") from None

    return handle
