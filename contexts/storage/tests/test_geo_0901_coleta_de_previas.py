"""GEO-0901 preview collection with in-memory persistence and object-store fakes."""

from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock
from uuid import UUID

import pytest

from contexts.storage.application.geo_0901_coleta_de_previas import PreviewCollector
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactTombstoneRecord,
    _new_id,
)
from contexts.storage.application.ports import (
    ObjectNotFoundError,
    ObjectStoreError,
    StoredObjectInfo,
)
from contexts.storage.domain.retention import ReferenceProof

pytestmark = pytest.mark.unit
NOW = datetime(2026, 1, 30, tzinfo=UTC)
TENANT, PROJECT, JOB = _new_id(), _new_id(), _new_id()


def artifact(
    *,
    tenant_id: UUID = TENANT,
    project_id: UUID = PROJECT,
    job_id: UUID = JOB,
    role: str = "mask",
    created_at: datetime = NOW - timedelta(days=16),
) -> JobArtifactRecord:
    artifact_id = _new_id()
    return JobArtifactRecord(
        artifact_id,
        tenant_id,
        project_id,
        job_id,
        role,
        "MASK",
        f"artifact://opaque/{artifact_id}",
        "a" * 64,
        5,
        "image/png",
        "RESTRICTED",
        created_at,
    )


class FakeCollection:
    def __init__(self, *artifacts: JobArtifactRecord) -> None:
        self.artifacts = artifacts
        self.objects = {(a.tenant_id, a.storage_uri) for a in artifacts}
        self.events: list[str] = []
        self.tombstones: dict[tuple[UUID, str], JobArtifactTombstoneRecord] = {}
        self.delete_failure: str | None = None
        self.finalize_failure = False

        self.repository = MagicMock()
        self.repository.insert_tombstone.side_effect = self.insert
        self.repository.list_created_before.side_effect = self.expired
        self.repository.list_pending_tombstones.side_effect = self.pending
        self.repository.list_tombstoned_ids.side_effect = self.tombstoned
        # Return unfiltered rows to exercise the service boundary on the manual path.
        self.repository.list_by_project.return_value = list(artifacts)
        self.repository.list_by_job.return_value = list(artifacts)
        self.store = MagicMock()
        self.store.head.side_effect = self.head
        self.store.delete.side_effect = self.delete
        self.references = MagicMock()
        self.references.verify.return_value = ReferenceProof(0, 0, 0, NOW)
        self.hold = MagicMock()
        self.hold.is_held.return_value = False
        self.collector = PreviewCollector(
            self.repository, self.store, self.references, TENANT, legal_hold=self.hold
        )

    def insert(self, record: JobArtifactTombstoneRecord) -> JobArtifactTombstoneRecord:
        if record.state == "DELETED" and self.finalize_failure:
            raise RuntimeError("database unavailable")
        self.events.append(record.state)
        return self.tombstones.setdefault((record.artifact_id, record.state), record)

    def expired(
        self,
        tenant: UUID,
        cutoff: datetime,
        limit: int,
        *,
        exclude_tombstones: bool,
        after: tuple[datetime, UUID] | None,
    ) -> list[JobArtifactRecord]:
        assert exclude_tombstones
        rows = [
            a
            for a in self.artifacts
            if a.tenant_id == tenant
            and a.created_at < cutoff
            and (after is None or (a.created_at, a.artifact_id) > after)
            and all(
                (a.artifact_id, state) not in self.tombstones for state in ("PENDING", "DELETED")
            )
        ]
        return sorted(rows, key=lambda a: (a.created_at, a.artifact_id))[:limit]

    def pending(
        self, tenant: UUID, limit: int, *, project_id: UUID | None, created_before: datetime | None
    ) -> list[JobArtifactTombstoneRecord]:
        return [
            row
            for row in self.tombstones.values()
            if row.tenant_id == tenant
            and row.state == "PENDING"
            and (project_id is None or row.project_id == project_id)
            and (created_before is None or row.created_at < created_before)
            and (row.artifact_id, "DELETED") not in self.tombstones
        ][:limit]

    def tombstoned(self, tenant: UUID, ids: list[UUID]) -> set[UUID]:
        return {
            row.artifact_id
            for row in self.tombstones.values()
            if row.tenant_id == tenant and row.state == "DELETED" and row.artifact_id in ids
        }

    def head(self, tenant: UUID, uri: str) -> StoredObjectInfo:
        self.events.append("head")
        if (tenant, uri) not in self.objects:
            raise ObjectNotFoundError(uri)
        return StoredObjectInfo(uri, "a" * 64, 5, "image/png", "b" * 64, "local")

    def delete(self, tenant: UUID, uri: str) -> None:
        self.events.append("delete")
        if self.delete_failure == uri:
            raise ObjectStoreError(uri)
        self.objects.discard((tenant, uri))


def test_order_metadata_and_counts_only() -> None:
    row = artifact()
    fake = FakeCollection(row)
    assert fake.collector.collect_expired(NOW, 15, limit=10) == {
        "examined": 1,
        "deleted": 1,
        "already_missing": 0,
        "held": 0,
        "skipped_unproven": 0,
        "failed": 0,
    }
    assert fake.events == ["head", "PENDING", "delete", "DELETED"]
    fake.store.delete.assert_called_once_with(TENANT, row.storage_uri)
    done = fake.tombstones[(row.artifact_id, "DELETED")]
    assert done.sha256 == row.sha256 and done.metadata_hash == "b" * 64
    assert done.reason == "expired-15d" and done.retention_class == "ephemeral"
    assert done.audit_reference == f"geo-0901:collect:{row.artifact_id}"
    assert done.provenance.actor == "maintenance_sweep"
    assert row.storage_uri not in repr(done)
    assert fake.collector.collect_expired(NOW, 15, limit=10)["examined"] == 0


def test_delete_failure_isolated_and_pending_is_retried_first() -> None:
    first = artifact(created_at=NOW - timedelta(days=18))
    second = artifact(created_at=NOW - timedelta(days=17))
    third = artifact()
    fake = FakeCollection(first, second, third)
    fake.delete_failure = first.storage_uri
    result = fake.collector.collect_expired(NOW, 15, limit=2)
    assert (result["failed"], result["deleted"], result["examined"]) == (1, 1, 2)
    assert (first.artifact_id, "PENDING") in fake.tombstones
    assert (first.artifact_id, "DELETED") not in fake.tombstones
    fake.delete_failure = None
    result = fake.collector.collect_expired(NOW, 15, limit=1)
    assert (result["deleted"], result["examined"]) == (1, 1)
    assert (first.artifact_id, "DELETED") in fake.tombstones
    assert (third.tenant_id, third.storage_uri) in fake.objects


@pytest.mark.parametrize("pending", [False, True])
def test_missing_is_idempotent(pending: bool) -> None:
    row = artifact()
    fake = FakeCollection(row)
    if pending:
        fake.finalize_failure = True
        assert fake.collector.collect_expired(NOW, 15, limit=2)["failed"] == 1
        fake.finalize_failure = False
    fake.objects.clear()
    result = fake.collector.collect_expired(NOW, 15, limit=2)
    assert (result["already_missing"], result["failed"]) == (1, 0)
    if pending:
        assert (row.artifact_id, "DELETED") in fake.tombstones
    else:
        assert fake.tombstones == {}
        fake.store.delete.assert_not_called()


@pytest.mark.parametrize("manual", [False, True])
def test_legal_hold_precedes_reference_check_and_deletion(manual: bool) -> None:
    row = artifact()
    fake = FakeCollection(row)
    fake.hold.is_held.return_value = True
    result = (
        fake.collector.clear_project(TENANT, PROJECT, 10)
        if manual
        else fake.collector.collect_expired(NOW, 15, limit=10)
    )
    assert result["held"] == 1 and not fake.events
    fake.hold.is_held.assert_called_once_with(TENANT, PROJECT, row.artifact_id)
    fake.references.verify.assert_not_called()


def test_hold_is_rechecked_on_pending_retry() -> None:
    row = artifact()
    fake = FakeCollection(row)
    fake.delete_failure = row.storage_uri
    assert fake.collector.collect_expired(NOW, 15, limit=1)["failed"] == 1
    fake.delete_failure = None
    fake.hold.is_held.return_value = True
    fake.events.clear()
    assert fake.collector.collect_expired(NOW, 15, limit=1)["held"] == 1
    assert not fake.events


def test_exact_safety_window_boundary() -> None:
    row = artifact()
    fake = FakeCollection(row)
    assert (
        fake.collector.collect_expired(NOW - timedelta(microseconds=1), 15, limit=1)["examined"]
        == 0
    )
    assert fake.collector.collect_expired(NOW, 15, limit=1)["deleted"] == 1


def test_manual_clear_has_no_window_and_checks_tenant_and_project() -> None:
    wanted = artifact(created_at=datetime.now(UTC) - timedelta(seconds=1))
    foreign_tenant = artifact(tenant_id=_new_id())
    foreign_project = artifact(project_id=_new_id())
    fake = FakeCollection(foreign_tenant, foreign_project, wanted)
    result = fake.collector.clear_project(TENANT, PROJECT, 2)
    assert result["examined"] == result["deleted"] == 1
    fake.store.delete.assert_called_once_with(TENANT, wanted.storage_uri)
    done = fake.tombstones[(wanted.artifact_id, "DELETED")]
    assert done.reason == "manual-clear" and done.provenance.actor == "owner"


@pytest.mark.parametrize(
    "proof", [None, ReferenceProof(1, 0, 0, NOW), ReferenceProof(0, 1, 0, NOW)]
)
def test_role_and_job_or_reference_proof_gate(proof: ReferenceProof | None) -> None:
    wrong_role, wrong_or_referenced_job = artifact(role="log"), artifact(job_id=_new_id())
    fake = FakeCollection(wrong_role, wrong_or_referenced_job)
    fake.references.verify.return_value = proof
    result = fake.collector.collect_expired(NOW, 15, limit=10)
    assert result["skipped_unproven"] == 2
    fake.references.verify.assert_called_once_with(wrong_or_referenced_job)
    assert not fake.events


def test_bounded_sweeps_advance_past_permanently_missing_rows() -> None:
    missing = artifact(created_at=NOW - timedelta(days=17))
    wanted = artifact()
    fake = FakeCollection(missing, wanted)
    fake.objects.remove((TENANT, missing.storage_uri))
    assert fake.collector.collect_expired(NOW, 15, limit=1)["already_missing"] == 1
    assert fake.collector.collect_expired(NOW, 15, limit=1)["deleted"] == 1
