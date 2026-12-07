"""List and download the artifacts of a job under an authenticated project."""

import logging
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from apps.api.routes.geo_0901_configurar_redis_worker import (
    Gate,
    Organization,
    Service,
    Tenant,
    _check_project,
    _guarded,
    _owned,
    _unavailable,
)
from apps.api.schemas.geo_0901_artefatos import (
    ARTIFACT_DOWNLOAD_RESPONSES,
    ARTIFACT_LIST_RESPONSES,
    ArtifactItem,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import MAX_MASK_SIDE
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.adapters.s3_adapter import StorageLimits, sha256_hex
from contexts.storage.application.geo_0901_expiracao_de_artefatos import (
    DEFAULT_RETENTION_DAYS,
    is_expired,
)
from contexts.storage.application.geo_0901_leitura_de_objeto import ObjectReadPort
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    ROLE_ARTIFACT_TYPES,
    JobArtifactRecord,
    JobArtifactRepositoryPort,
)
from contexts.storage.application.ports import ObjectNotFoundError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)

router = APIRouter(tags=["jobs"])
_LOGGER = logging.getLogger("uvicorn.error")
_SERVED_EXTENSIONS = {"image/png": "png", "image/tiff": "tif"}


@dataclass(frozen=True)
class ArtifactAccess:
    repository: JobArtifactRepositoryPort
    reader: ObjectReadPort
    retention_days: int = DEFAULT_RETENTION_DAYS


def _artifact_root(value: str) -> Path:
    """Same rule as the worker's GEO_JOB_ARTIFACT_ROOT validation."""
    path = Path(value)
    if not value.strip() or "\x00" in value or ".." in path.parts:
        raise ValueError
    return path


def get_artifact_access(request: Request) -> ArtifactAccess:
    """Binding point: 503 (no echo) when GEO_JOB_ARTIFACT_ROOT is absent or invalid."""
    try:
        root = _artifact_root(os.environ["GEO_JOB_ARTIFACT_ROOT"])
    except (KeyError, ValueError):
        _unavailable()
    limits = StorageLimits(
        default_max_bytes=4 * (MAX_MASK_SIDE + 1) ** 2,
        allowed_media_types=frozenset(_SERVED_EXTENSIONS),
    )
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    retention_days = getattr(request.state, "job_artifact_retention_days", DEFAULT_RETENTION_DAYS)
    return ArtifactAccess(
        JobArtifactRepository(transactions), LocalDiskObjectStore(root, limits), retention_days
    )


Access = Annotated[ArtifactAccess, Depends(get_artifact_access)]


def _job_artifacts(
    access: ArtifactAccess, tenant: str, project_id: UUID, job_id: UUID
) -> list[JobArtifactRecord]:
    project = project_id  # job_artifact.project_id stores the real project id
    rows = access.repository.list_by_job(derive_uuid7("tenant", tenant), job_id)
    return sorted(
        (row for row in rows if row.project_id == project), key=lambda r: (r.created_at, r.role)
    )


@router.get(
    "/projects/{project_id}/jobs/{job_id}/artifacts",
    response_model=list[ArtifactItem],
    responses=ARTIFACT_LIST_RESPONSES,
)
def list_artifacts(
    project_id: UUID,
    job_id: UUID,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
    access: Access,
) -> list[ArtifactItem]:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        _owned(service, tenant, project_id, job_id)
        return [
            ArtifactItem(
                role=row.role,
                artifact_type=row.artifact_type,
                media_type=row.media_type,
                size_bytes=row.size_bytes,
                sha256=row.sha256,
                created_at=row.created_at,
            )
            for row in _job_artifacts(access, tenant, project_id, job_id)
        ]


@router.get(
    "/projects/{project_id}/jobs/{job_id}/artifacts/{role}",
    response_class=Response,
    responses=ARTIFACT_DOWNLOAD_RESPONSES,
)
def download_artifact(
    project_id: UUID,
    job_id: UUID,
    role: str,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
    access: Access,
) -> Response:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        job = _owned(service, tenant, project_id, job_id)
        if role not in ROLE_ARTIFACT_TYPES:
            raise HTTPException(status_code=404)
        matches = [r for r in _job_artifacts(access, tenant, project_id, job_id) if r.role == role]
        if not matches or matches[-1].media_type not in _SERVED_EXTENSIONS:
            raise HTTPException(status_code=404)
        record = matches[-1]
        if job.job_type == "prepare_preview" and is_expired(
            record.created_at, datetime.now(UTC), access.retention_days
        ):
            raise HTTPException(status_code=404)
        try:
            data = access.reader.read_object(
                derive_uuid7("tenant", tenant), record.storage_uri, record.size_bytes
            )
        except ObjectNotFoundError:
            raise HTTPException(status_code=404) from None
        except Exception as error:
            _LOGGER.warning("artifacts: read failed (%s)", type(error).__name__)
            raise HTTPException(status_code=500) from None
        if sha256_hex(data) != record.sha256:
            _LOGGER.warning("artifacts: digest differs from the record")
            raise HTTPException(status_code=500)
        extension = _SERVED_EXTENSIONS[record.media_type]
        return Response(
            content=data,
            media_type=record.media_type,
            headers={
                "Content-Length": str(len(data)),
                "Cache-Control": "private, no-store",
                "X-Content-Type-Options": "nosniff",
                "Content-Disposition": f'inline; filename="{role}.{extension}"',
                "ETag": f'"{record.sha256}"',
            },
        )
