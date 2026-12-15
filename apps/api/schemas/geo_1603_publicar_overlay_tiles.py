"""Publish an existing, authorized overlay COG."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PublishOverlayBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: UUID


class PublishedOverlayBody(BaseModel):
    tileset_id: UUID
    asset_id: UUID
    project_id: UUID
    run_id: UUID
    url: str
    version: str
    max_zoom: int
    reload_token: str
