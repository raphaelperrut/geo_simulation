"""DTOs HTTP para os endpoints de projeto."""

from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict

from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import require_id


def _validate_name(value: str) -> str:
    return require_id("name", value)


ProjectName = Annotated[str, AfterValidator(_validate_name)]


class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: ProjectName


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: ProjectName


class ProjectResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: UUID
    name: str
    archived_at: AwareDatetime | None
