"""GEO-0404: invariants for external source usage audit events."""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID

import pytest

from contexts.catalog.domain.provider_policy import BoundingPolygon
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent

pytestmark = pytest.mark.unit

EVENT = SourceUsageAuditEvent(
    audit_id=UUID("019b76da-a800-7000-8000-000000000001"),
    project_id="proj",
    source_id="src",
    actor_id="u1",
    provider_policy_id="pp",
    policy_version="1",
    event_kind="ATTEMPT",
    operation="can_view",
    decision="ALLOW",
    occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("zoom", -1),
        ("zoom", 31),
        ("zoom", True),
        ("tiles", ("10/abc/2",)),
        ("tiles", ("10/1/2",) * 257),
        ("event_kind", "ACCEPT"),
        ("operation", "can_fly"),
        ("decision", "UNKNOWN"),
        ("bbox", "SRID=3857;POLYGON((0 0, 1 0, 1 1, 0 0))"),
        ("raster_window", "-1,0,1,1"),
        ("raster_window", "0,0,0,1"),
        ("raster_window", "0,0,1,00"),
        ("actor_id", "  "),
        ("audit_id", UUID("019b76da-a800-4000-8000-000000000001")),
    ],
)
def test_invalid_audit_event(field: str, value: object) -> None:
    with pytest.raises(ValueError, match=field if field != "tiles" else "tile"):
        replace(EVENT, **{field: value})  # type: ignore[arg-type]


def test_attestation_requires_an_id() -> None:
    with pytest.raises(ValueError, match="attestation_id"):
        replace(EVENT, event_kind="ATTESTATION")


@pytest.mark.geo
def test_audit_event_accepts_zoom_and_tile_limits() -> None:
    bbox = BoundingPolygon(((0, 0), (1, 0), (1, 1), (0, 0)))
    assert replace(EVENT, bbox=bbox, zoom=0).bbox == bbox
    tiles = tuple(f"30/{i}/0" for i in range(256))
    assert replace(EVENT, zoom=30, tiles=tiles).tiles == tiles
