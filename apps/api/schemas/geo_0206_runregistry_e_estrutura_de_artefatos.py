"""Public DTOs for the RunRegistry API (GEO-0206)."""

import json
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

WorkflowIdentifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")]


class RunCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workflow_name: WorkflowIdentifier
    workflow_version: WorkflowIdentifier
    inputs: dict[str, JsonValue] = Field(default_factory=dict)

    @field_validator("inputs")
    @classmethod
    def validate_inputs(cls, value: dict[str, JsonValue]) -> dict[str, JsonValue]:
        # Non-finite values have no JSON representation for the lineage digest.
        json.dumps(value, allow_nan=False)
        return value


class RunResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    run_id: UUID
    status: Literal["QUEUED", "RUNNING", "SUCCEEDED", "FAILED"]


class ArtifactReferenceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    artifact_id: UUID
    artifact_type: Literal["RUN_METADATA", "MODEL_METADATA", "LOG", "REFERENCE"]
    sha256: str
    size_bytes: int
    media_type: str
