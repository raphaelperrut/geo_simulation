"""GEO-1203 Quick Edit HTTP schemas. Server-assigned ids and seeds are never accepted."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

OpaqueId = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{8,64}$")]
LayerBaseId = Annotated[str, StringConstraints(pattern=r"^(?:geo-xyz|[A-Za-z0-9_-]{8,64})$")]


class QuickEditRequestV1(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instruction: Annotated[str, StringConstraints(min_length=1, max_length=1000)]
    source_id: OpaqueId
    base_id: LayerBaseId
    mask_id: OpaqueId
    variations: int = Field(default=1, ge=1, le=3)


class QuickEditChoiceV1(BaseModel):
    model_config = ConfigDict(extra="forbid")

    index: int = Field(ge=0, le=2)


class VariationLineageV1(BaseModel):
    lineage_id: str
    index: int
    seed: int
    prompt_bundle_hash: str
    backend_id: str
    model_version: str
    routing_decision_hash: str
    audit_id: str
    plan_hash: str
    state: str


class QuickEditSessionV1(BaseModel):
    session_id: str
    state: str
    base_sha256: str
    overlay_active: bool
    variations: list[VariationLineageV1]
