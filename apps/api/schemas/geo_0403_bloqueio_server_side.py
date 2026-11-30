"""GEO-0207 request schema for the GEO-0403 edit guard."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

OpaqueIdV1 = Annotated[str, StringConstraints(pattern=r"^[a-z]{2,6}_[0-9A-Za-z]{8,64}$")]


class EditRequestV1(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: OpaqueIdV1
    scene_id: OpaqueIdV1
    operation: Literal["ADD", "REMOVE", "REPLACE", "RESHAPE", "REFINE"]
    aoi_ref: OpaqueIdV1
    revision_target: OpaqueIdV1
