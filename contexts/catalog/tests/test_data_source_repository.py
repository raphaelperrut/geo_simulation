"""GEO-0205: scoped DataSource reads over a shared set of persisted rows."""

import sqlite3
from collections.abc import Iterator
from typing import Any
from uuid import UUID

import pytest

from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    Scope,
    SourceKind,
)

pytestmark = pytest.mark.integration_database

SCOPE = Scope("tenant-a", "org-a")
OTHER_ORGANIZATION = Scope("tenant-a", "org-b")
OTHER_TENANT = Scope("tenant-b", "org-a")


class SQLiteConnection:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def execute(self, query: str, params: Any = ()) -> sqlite3.Cursor:
        return self.connection.execute(query.replace("%s", "?"), params)


@pytest.fixture
def repository() -> Iterator[DataSourceRepository]:
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("""
            CREATE TABLE data_source (
                data_source_id TEXT PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                organization_id TEXT NOT NULL,
                source_id TEXT NOT NULL,
                owner_principal_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                location TEXT NOT NULL,
                provider_policy_id TEXT NOT NULL,
                provider_id TEXT NOT NULL,
                license_text_hash TEXT,
                geo_spec TEXT NOT NULL,
                UNIQUE (tenant_id, source_id)
            )
        """)
        yield DataSourceRepository(SQLiteConnection(connection))
    finally:
        connection.close()


def _source(index: int, scope: Scope, kind: SourceKind = SourceKind.GEOTIFF) -> DataSource:
    return DataSource(
        scope=scope,
        source_id=f"source-{index}",
        owner_principal_id="principal-a",
        kind=kind,
        location="tiles/area.tif",
        provider_policy_id="policy-a",
        spec=GeoSpec(
            4326, Affine(0.1, 0, 0, 0, -0.1, 1), Bounds(0, 0, 1, 1), NoData(NoDataMode.NAN)
        ),
        data_source_id=UUID(f"00000000-0000-7000-8000-{index:012x}"),
        provider_id="provider-a",
        license_text_hash="a" * 64,
    )


def test_list_sources_scopes_filters_and_orders_before_paging(
    repository: DataSourceRepository,
) -> None:
    first = _source(3, SCOPE)
    middle = _source(4, SCOPE, SourceKind.LOCAL_MOSAIC)
    last = _source(5, SCOPE)
    for source in (last, _source(1, OTHER_ORGANIZATION), first, _source(2, OTHER_TENANT), middle):
        repository.save(source)

    assert repository.list_sources("tenant-a", "org-a", limit=10, offset=0) == [first, middle, last]
    assert repository.list_sources("tenant-a", "org-a", limit=1, offset=1) == [middle]
    assert repository.list_sources(
        "tenant-a", "org-a", kind=SourceKind.GEOTIFF, limit=1, offset=1
    ) == [last]
    assert repository.list_sources("tenant-a", "org-missing", limit=10, offset=0) == []


def test_open_checks_both_scope_fields_and_the_source_id(repository: DataSourceRepository) -> None:
    source = _source(1, SCOPE)
    repository.save(source)

    assert repository.open(SCOPE, source.data_source_id) == source
    assert repository.open(OTHER_ORGANIZATION, source.data_source_id) is None
    assert repository.open(OTHER_TENANT, source.data_source_id) is None
    assert repository.open(SCOPE, _source(2, SCOPE).data_source_id) is None
    assert repository.open_by_source_id(SCOPE, source.source_id) == source
    assert repository.open_by_source_id(OTHER_ORGANIZATION, source.source_id) is None
    assert repository.open_by_source_id(OTHER_TENANT, source.source_id) is None
    assert repository.open_by_source_id(SCOPE, "missing") is None
