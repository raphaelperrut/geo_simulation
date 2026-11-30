"""Immutable Catalog evidence for an external source usage attempt or attestation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from contexts.catalog.domain.provider_policy import (
    CAPABILITIES,
    DECISIONS,
    BoundingPolygon,
    _require_aware,
    _require_text,
    _require_uuid7,
)

_TILE = re.compile(r"-?[0-9]+/-?[0-9]+/-?[0-9]+")
_RASTER_WINDOW = re.compile(r"[0-9]+,[0-9]+,0*[1-9][0-9]*,0*[1-9][0-9]*")


@dataclass(frozen=True, kw_only=True)
class SourceUsageAuditEvent:
    audit_id: UUID
    project_id: str
    source_id: str
    actor_id: str
    provider_policy_id: str
    policy_version: str
    event_kind: str
    operation: str
    decision: str
    occurred_at: datetime
    attestation_id: UUID | None = None
    bbox: BoundingPolygon | None = None
    zoom: int | None = None
    tiles: tuple[str, ...] | None = None
    raster_window: str | None = None
    correlation_id: str | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.audit_id, "audit_id")
        _require_text(self, "actor_id")
        _require_aware(self.occurred_at, "occurred_at")
        for field in ("project_id", "source_id", "provider_policy_id", "policy_version"):
            if not isinstance(getattr(self, field), str):
                raise ValueError(f"{field} must be text")
        if self.event_kind not in ("ATTEMPT", "ATTESTATION"):
            raise ValueError("unsupported event_kind")
        if self.operation not in CAPABILITIES:
            raise ValueError("unsupported operation")
        if not isinstance(self.decision, str) or self.decision not in DECISIONS:
            raise ValueError("unsupported decision")
        if self.event_kind == "ATTESTATION" and self.attestation_id is None:
            raise ValueError("ATTESTATION requires attestation_id")
        if self.attestation_id is not None and not isinstance(self.attestation_id, UUID):
            raise ValueError("attestation_id must be a UUID")
        if self.bbox is not None and not isinstance(self.bbox, BoundingPolygon):
            raise ValueError("bbox must be a BoundingPolygon (EPSG:4326)")
        if self.zoom is not None and (type(self.zoom) is not int or not 0 <= self.zoom <= 30):
            raise ValueError("zoom must be an integer between 0 and 30")
        if self.tiles is not None:
            if not isinstance(self.tiles, tuple) or len(self.tiles) > 256:
                raise ValueError("tiles must be a tuple of at most 256 entries")
            if any(not isinstance(tile, str) or not _TILE.fullmatch(tile) for tile in self.tiles):
                raise ValueError("each tile must use integer z/x/y")
        if self.raster_window is not None and (
            not isinstance(self.raster_window, str)
            or not _RASTER_WINDOW.fullmatch(self.raster_window)
        ):
            raise ValueError("raster_window must use col,row,width,height with positive dimensions")
        if self.correlation_id is not None and not isinstance(self.correlation_id, str):
            raise ValueError("correlation_id must be text")
