"""AC-GEO-1604-FR-01 (GEO_NUMERIC_FIXTURE): decision state machine on tiny synthetic rasters."""

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import numpy as np
import pytest

from contexts.editing.application.geo_1601_maskcompositor import (
    EmptyCompositionMaskError,
    GeoRaster,
    compose,
)
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    DecisionAction,
    EditRevision,
    OutboxEvent,
    PreviewDecisionService,
    RevisionAlreadyFinalizedError,
    RevisionNotFoundError,
    RevisionStatus,
    RevisionVersionConflictError,
    numeric_diff,
    raster_hash,
)
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask, PatchGrid

pytestmark = pytest.mark.geo
_MANIFEST = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-1604/manifest.json"


class Store:
    """In-memory unit of work with snapshot rollback (stands in for PostgreSQL)."""

    def __init__(self, fail_outbox: bool = False) -> None:
        self.revisions: dict[UUID, EditRevision] = {}
        self.outbox: list[OutboxEvent] = []
        self.commands: dict[UUID, tuple[UUID, DecisionAction, UUID | None]] = {}
        self.fail_outbox = fail_outbox

    @contextmanager
    def begin(self) -> Iterator["Store"]:
        snapshot = (dict(self.revisions), list(self.outbox), dict(self.commands))
        try:
            yield self
        except BaseException:
            self.revisions, self.outbox, self.commands = snapshot
            raise

    def get(self, revision_id: UUID) -> EditRevision | None:
        return self.revisions.get(revision_id)

    def save(self, revision: EditRevision) -> None:
        self.revisions[revision.revision_id] = revision

    def count_children(self, revision_id: UUID) -> int:
        return sum(r.parent_revision_id == revision_id for r in self.revisions.values())

    def append_outbox(self, event: OutboxEvent) -> None:
        if self.fail_outbox:
            raise RuntimeError("outbox down")
        self.outbox.append(event)

    def recorded(self, command_id: UUID) -> tuple[UUID, DecisionAction, UUID | None] | None:
        return self.commands.get(command_id)

    def record(
        self, command_id: UUID, revision_id: UUID, action: DecisionAction, created: UUID | None
    ) -> None:
        self.commands[command_id] = (revision_id, action, created)


class Overlays:
    def __init__(self) -> None:
        self.removed: list[str] = []

    def unpublish(self, overlay_id: str) -> None:
        self.removed.append(overlay_id)


@pytest.fixture
def spec() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    return data


@pytest.fixture
def rasters(spec: dict[str, Any]) -> tuple[GeoRaster, GeoRaster, Mask]:
    g = spec["grid"]
    grid = PatchGrid(g["crs"], tuple(g["transform"]), g["width"], g["height"])
    shape = (3, grid.height, grid.width)
    base = GeoRaster(np.full(shape, spec["base_value"], dtype=np.uint8), grid)
    overlay = GeoRaster(np.full(shape, spec["overlay_value"], dtype=np.uint8), grid)
    rows = spec["mask_rows"]
    mask = Mask(len(rows[0]), len(rows), bytes(int(c) for r in rows for c in r))
    return base, overlay, mask


def _setup(fail_outbox: bool = False) -> tuple[Store, Overlays, PreviewDecisionService, UUID]:
    store, overlays = Store(fail_outbox), Overlays()
    revision = EditRevision(uuid4(), uuid4(), RevisionStatus.DRAFT, 1, "h0", overlay_id="ov-1")
    store.revisions[revision.revision_id] = revision
    return store, overlays, PreviewDecisionService(store, overlays), revision.revision_id


def test_numeric_diff_counts_masked_pixels(
    spec: dict[str, Any], rasters: tuple[GeoRaster, GeoRaster, Mask]
) -> None:
    base, overlay, mask = rasters
    after = compose(base, overlay, mask)
    diff = numeric_diff(base, after)
    assert diff["changed_pixels"] == mask.data.count(1)
    assert diff["total_pixels"] == spec["grid"]["width"] * spec["grid"]["height"]
    assert diff["before_hash"] == raster_hash(base) != diff["after_hash"]
    assert numeric_diff(base, base)["changed_pixels"] == 0


def test_accept_is_atomic_versioned_and_idempotent() -> None:
    store, _, service, rid = _setup()
    command = uuid4()
    first = service.accept(rid, command, 1)
    assert (first.revision.status, first.revision.version, first.replayed) == (
        RevisionStatus.ACCEPTED,
        2,
        False,
    )
    again = service.accept(rid, command, 1)
    assert again.replayed and again.revision == first.revision
    assert [e.event_type for e in store.outbox] == ["EditRevisionAccepted"]
    assert store.outbox[0].event_version == 1


def test_discard_rolls_overlay_back_without_deleting_revision() -> None:
    store, overlays, service, rid = _setup()
    result = service.discard(rid, uuid4(), 1)
    assert result.revision.status is RevisionStatus.DISCARDED
    assert overlays.removed == ["ov-1"]
    assert rid in store.revisions
    assert store.outbox[0].event_type == "EditRevisionDiscarded"


def test_invalid_transitions_are_rejected() -> None:
    store, overlays, service, rid = _setup()
    service.discard(rid, uuid4(), 1)
    for call in (service.accept, service.discard):
        with pytest.raises(RevisionAlreadyFinalizedError):
            call(rid, uuid4(), 2)
    assert len(store.outbox) == 1 and overlays.removed == ["ov-1"]
    _, _, other, rid2 = _setup()
    with pytest.raises(RevisionVersionConflictError):
        other.accept(rid2, uuid4(), 7)
    with pytest.raises(RevisionNotFoundError):
        other.accept(uuid4(), uuid4(), 1)


def test_command_id_cannot_be_reused_for_another_decision() -> None:
    _, _, service, rid = _setup()
    command = uuid4()
    service.accept(rid, command, 1)
    with pytest.raises(CommandReusedError):
        service.discard(rid, command, 1)


def test_variation_creates_new_revision_and_keeps_original_hash(
    rasters: tuple[GeoRaster, GeoRaster, Mask],
) -> None:
    base, overlay, mask = rasters
    store, _, service, rid = _setup()
    original_hash = store.revisions[rid].content_hash
    command = uuid4()
    result = service.generate_variation(rid, command, 1, base, overlay, mask)
    assert result.created is not None and result.created.parent_revision_id == rid
    assert result.created.status is RevisionStatus.DRAFT
    assert result.created.content_hash == raster_hash(compose(base, overlay, mask))
    assert result.revision.content_hash == original_hash
    assert result.revision.status is RevisionStatus.VARIATION_GENERATED
    assert result.variation_count == 1
    replay = service.generate_variation(rid, command, 1, base, overlay, mask)
    assert replay.replayed and len(store.revisions) == 2
    assert [e.event_type for e in store.outbox] == ["EditRevisionVariationGenerated"]


def test_composition_error_leaves_no_state(rasters: tuple[GeoRaster, GeoRaster, Mask]) -> None:
    base, overlay, mask = rasters
    store, _, service, rid = _setup()
    empty = Mask(mask.width, mask.height, bytes(len(mask.data)))
    with pytest.raises(EmptyCompositionMaskError):
        service.generate_variation(rid, uuid4(), 1, base, overlay, empty)
    assert store.revisions[rid].status is RevisionStatus.DRAFT and not store.outbox


def test_outbox_failure_rolls_back_every_write(
    rasters: tuple[GeoRaster, GeoRaster, Mask],
) -> None:
    base, overlay, mask = rasters
    store, overlays, service, rid = _setup(fail_outbox=True)
    before = dict(store.revisions)
    calls: tuple[Callable[[], object], ...] = (
        lambda: service.accept(rid, uuid4(), 1),
        lambda: service.discard(rid, uuid4(), 1),
        lambda: service.generate_variation(rid, uuid4(), 1, base, overlay, mask),
    )
    for call in calls:
        with pytest.raises(RuntimeError):
            call()
    assert store.revisions == before and not store.outbox and not store.commands
    assert overlays.removed == []
