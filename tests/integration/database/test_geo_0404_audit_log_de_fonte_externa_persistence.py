"""GEO-0404: external source audit persistence and permissions on PostGIS."""

import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from contexts.catalog.adapters.persistence.geo_0404_audit_log_de_fonte_externa import (
    SourceUsageAuditRepository,
)
from contexts.catalog.adapters.persistence.license_attestation_repository import (
    LicenseAttestationRepository,
)
from contexts.catalog.domain.provider_policy import BoundingPolygon, LicenseAttestation
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = pytest.mark.integration_database


@pytest.fixture
def transactions() -> TransactionManager:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("requires a dedicated local PostGIS scaffold database")
    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


def _uuid7() -> UUID:
    raw = bytearray(uuid4().bytes)
    raw[6] = (raw[6] & 0x0F) | 0x70
    return UUID(bytes=bytes(raw))


@pytest.fixture
def attempt() -> SourceUsageAuditEvent:
    return SourceUsageAuditEvent(
        audit_id=_uuid7(),
        project_id="proj",
        source_id="src",
        actor_id="u1",
        provider_policy_id="pp",
        policy_version="1",
        event_kind="ATTEMPT",
        operation="can_view",
        decision="REQUIRE_ATTESTATION",
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        bbox=BoundingPolygon(((0, 0), (1, 0), (1, 1), (0, 0))),
        zoom=12,
        tiles=("12/2048/2048", "12/2049/2048"),
        raster_window="0,16,256,128",
        correlation_id="corr-1",
    )


def test_attempt_and_attestation_round_trip_by_tenant(
    transactions: TransactionManager, attempt: SourceUsageAuditEvent
) -> None:
    tenant, other = f"t-{uuid4().hex}", f"o-{uuid4().hex}"
    with transactions.transaction("local") as connection:
        repo = SourceUsageAuditRepository(connection, tenant_id=tenant)
        repo.save(attempt)
        attestation = LicenseAttestation(
            attestation_id=_uuid7(),
            provider_policy_id=attempt.provider_policy_id,
            provider_id="provider",
            policy_version=attempt.policy_version,
            attested_by=attempt.actor_id,
            attested_at=attempt.occurred_at + timedelta(seconds=1),
            tenant_id=tenant,
            project_id=attempt.project_id,
            source_id=attempt.source_id,
            text_hash="a" * 64,
        )
        LicenseAttestationRepository(connection).save(attestation)
        accepted = replace(
            attempt,
            audit_id=_uuid7(),
            event_kind="ATTESTATION",
            decision="ALLOW",
            attestation_id=attestation.attestation_id,
            occurred_at=attestation.attested_at,
            bbox=None,
            zoom=None,
            tiles=None,
            raster_window=None,
            correlation_id=None,
        )
        repo.save(accepted)

    with transactions.transaction("local") as connection:
        repo = SourceUsageAuditRepository(connection, tenant_id=tenant)
        assert repo.by_id(attempt.audit_id) == attempt
        assert repo.by_id(accepted.audit_id) == accepted
        assert repo.list_by_source(attempt.source_id) == [attempt, accepted]
        assert repo.list_by_source("other-source") == []
        other_repo = SourceUsageAuditRepository(connection, tenant_id=other)
        assert other_repo.by_id(attempt.audit_id) is None
        assert other_repo.list_by_source(attempt.source_id) == []


@pytest.mark.parametrize(
    "statement",
    (
        "UPDATE source_usage_audit SET zoom = 5 WHERE audit_id = %s",
        "DELETE FROM source_usage_audit WHERE audit_id = %s",
    ),
)
def test_runtime_cannot_change_audit_rows(
    transactions: TransactionManager, attempt: SourceUsageAuditEvent, statement: str
) -> None:
    from psycopg.errors import InsufficientPrivilege

    with transactions.transaction("local") as connection:
        repo = SourceUsageAuditRepository(connection, tenant_id=f"t-{uuid4().hex}")
        repo.save(attempt)
        with pytest.raises(InsufficientPrivilege), connection.transaction():
            connection.execute(statement, (attempt.audit_id,))
        assert repo.by_id(attempt.audit_id) == attempt


def test_attestation_foreign_key_requires_an_existing_record(
    transactions: TransactionManager, attempt: SourceUsageAuditEvent
) -> None:
    from psycopg.errors import ForeignKeyViolation

    with transactions.transaction("local") as connection:
        repo = SourceUsageAuditRepository(connection, tenant_id=f"t-{uuid4().hex}")
        with pytest.raises(ForeignKeyViolation), connection.transaction():
            repo.save(replace(attempt, event_kind="ATTESTATION", attestation_id=_uuid7()))
        assert repo.by_id(attempt.audit_id) is None
