"""Create preview jobs from authenticated project and cache scope."""

import json
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException

from apps.api.routes.geo_0701_cache_aoi import _load_sources
from apps.api.routes.geo_0901_configurar_redis_worker import (
    Gate,
    Organization,
    Service,
    Tenant,
    _check_project,
    _guarded,
)
from apps.api.schemas.geo_0901_configurar_redis_worker import (
    IDEMPOTENCY_KEY_PATTERN,
    MAX_PAYLOAD_BYTES,
    JobAccepted,
)
from apps.api.schemas.geo_0901_previa import PREVIEW_RESPONSES, CreatePreviewRequest
from contexts.editing.application.geo_0901_plano_de_edicao_json import parse_edit_plan
from contexts.editing.domain.errors import EditingError
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.raster.domain.geo_0701_cache_aoi import AoiRequest, InvalidAoiError

router = APIRouter(tags=["jobs"])


@router.post(
    "/projects/{project_id}/previews",
    status_code=202,
    response_model=JobAccepted,
    responses=PREVIEW_RESPONSES,
)
def create_preview(
    project_id: UUID,
    body: CreatePreviewRequest,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
    idempotency_key: Annotated[
        str | None, Header(alias="Idempotency-Key", pattern=IDEMPOTENCY_KEY_PATTERN)
    ] = None,
) -> JobAccepted:
    project = str(project_id)
    edit_plan = body.edit_plan.model_dump()
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        if body.source_id not in _load_sources():
            raise HTTPException(status_code=422)
        west, south, east, north = body.bbox
        if not (west < east and south < north):
            raise HTTPException(status_code=422)
        try:
            AoiRequest(tenant, project, body.source_id, body.bbox, body.zoom)
            parse_edit_plan(edit_plan)
        except (EditingError, InvalidAoiError, OverflowError):
            raise HTTPException(status_code=422) from None

        payload = {
            "cache_tenant": tenant,
            "project_id": project,
            "source_id": body.source_id,
            "bbox": list(body.bbox),
            "zoom": body.zoom,
            "edit_plan": edit_plan,
        }
        if len(json.dumps(payload).encode()) > MAX_PAYLOAD_BYTES:
            raise HTTPException(status_code=413)
        record = service.create_job(
            tenant_id=derive_uuid7("tenant", tenant),
            organization_id=derive_uuid7("organization", principal.organization_id),
            project_id=derive_uuid7("project", project),
            job_type="prepare_preview",
            queue="cpu",
            payload=payload,
            idempotency_key=f"{project}:{idempotency_key or uuid4()}",
        )
    return JobAccepted(
        job_id=record.job_id, state=record.state, progress_phase=record.progress_phase
    )
