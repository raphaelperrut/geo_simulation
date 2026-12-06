"""Public request contract for a preview of cached imagery."""

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictInt

from apps.api.schemas.geo_0901_configurar_redis_worker import CREATE_JOB_RESPONSES
from contexts.editing.domain.geo_0703_operacoes_de_mascara import MAX_PLAN_STEPS

Coordinate = Annotated[StrictFloat, Field(allow_inf_nan=False)]

PREVIEW_RESPONSES = {
    status: response for status, response in CREATE_JOB_RESPONSES.items() if status != 415
}


class PreviewEditPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    steps: list[dict[str, Any]] = Field(max_length=MAX_PLAN_STEPS)


class CreatePreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1, max_length=128)
    bbox: tuple[Coordinate, Coordinate, Coordinate, Coordinate]
    zoom: StrictInt = Field(ge=0, le=22)
    edit_plan: PreviewEditPlan
