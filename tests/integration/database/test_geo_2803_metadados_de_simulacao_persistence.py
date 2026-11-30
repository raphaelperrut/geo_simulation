"""GEO-2803: simulation metadata persistence and permissions on PostGIS."""

import os
from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from contexts.catalog.adapters.persistence.geo_2803_metadados_de_simulacao import (
    SimulationMetadataRepository,
)
from contexts.catalog.domain.simulation_metadata import SimulationMetadata, prompt_digest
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
def metadata() -> SimulationMetadata:
    prompt = "Flooded urban block, árvores"
    return SimulationMetadata(
        simulation_id=_uuid7(),
        project_id="proj",
        source_id="src",
        created_by="u1",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        output_sha256="a" * 64,
        output_media_type="image/png",
        prompt_text=prompt,
        prompt_sha256=prompt_digest(prompt),
        engine_name="engine",
        engine_version="1.0",
        seed=2**40,
        parameters={"steps": 30, "nested": {"scale": [1, 2.5]}},
        correlation_id="corr-1",
    )


def test_round_trip_and_tenant_isolation(
    transactions: TransactionManager, metadata: SimulationMetadata
) -> None:
    tenant, other = f"t-{uuid4().hex}", f"o-{uuid4().hex}"
    minimal = replace(
        metadata,
        simulation_id=_uuid7(),
        source_id=None,
        output_sha256=None,
        output_media_type=None,
        engine_name=None,
        engine_version=None,
        correlation_id=None,
    )
    with transactions.transaction("local") as connection:
        repo = SimulationMetadataRepository(connection, tenant_id=tenant)
        repo.save(metadata)
        repo.save(minimal)
    with transactions.transaction("local") as connection:
        repo = SimulationMetadataRepository(connection, tenant_id=tenant)
        assert repo.by_id(metadata.simulation_id) == metadata
        assert repo.by_id(minimal.simulation_id) == minimal
        expected = sorted([metadata, minimal], key=lambda item: item.simulation_id)
        assert repo.list_by_project("proj") == expected
        other_repo = SimulationMetadataRepository(connection, tenant_id=other)
        assert other_repo.by_id(metadata.simulation_id) is None
        assert other_repo.list_by_project("proj") == []


@pytest.mark.parametrize(
    "statement",
    (
        "UPDATE simulation_metadata SET seed = 1 WHERE simulation_id = %s",
        "DELETE FROM simulation_metadata WHERE simulation_id = %s",
    ),
)
def test_runtime_cannot_change_rows(
    transactions: TransactionManager, metadata: SimulationMetadata, statement: str
) -> None:
    from psycopg.errors import InsufficientPrivilege

    with transactions.transaction("local") as connection:
        repo = SimulationMetadataRepository(connection, tenant_id=f"t-{uuid4().hex}")
        repo.save(metadata)
        with pytest.raises(InsufficientPrivilege), connection.transaction():
            connection.execute(statement, (metadata.simulation_id,))
        assert repo.by_id(metadata.simulation_id) == metadata
