"""GEO-0402: persistence of versioned source terms and license attestation (PostGIS, CI only)."""

import os
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest

from contexts.catalog.adapters.persistence.license_attestation_repository import (
    LicenseAttestationRepository,
)
from contexts.catalog.adapters.persistence.source_terms_repository import SourceTermsRepository
from contexts.catalog.domain.provider_policy import BoundingPolygon, LicenseAttestation
from contexts.catalog.domain.source_terms import SourceTerms

pytestmark = pytest.mark.integration_database

T0 = datetime(2026, 1, 1, tzinfo=UTC)
SQUARE = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.0, 0.0))


@pytest.fixture
def transactions() -> Any:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("requires a dedicated local PostGIS scaffold database")
    from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
        ConnectionFactory,
        TenantResolver,
        TransactionManager,
    )
    from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


def _uuid7() -> UUID:
    raw = bytearray(uuid4().bytes)
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def _attestation(terms: SourceTerms, tenant: str, **over: Any) -> LicenseAttestation:
    base: dict[str, Any] = {
        "attestation_id": _uuid7(),
        "provider_policy_id": "pp",
        "provider_id": "prov",
        "policy_version": "1",
        "attested_by": "u1",
        "attested_at": T0,
        "tenant_id": tenant,
        "project_id": "proj",
        "source_id": "src",
        "text_hash": terms.license_text_hash,
        "terms_id": terms.terms_id,
        "terms_version": terms.version,
        "accepted_capabilities": frozenset({"can_view", "can_persist_source_pixels"}),
        "bbox": BoundingPolygon(SQUARE),
    }
    base.update(over)
    return LicenseAttestation(**base)


def test_terms_and_attestation_roundtrip_and_fail_closed(transactions: Any) -> None:
    import psycopg

    tenant, other = f"t-{uuid4().hex}", f"o-{uuid4().hex}"
    terms = SourceTerms.create(f"terms-{uuid4().hex}", 1, "licence text", T0)
    with transactions.transaction("local") as connection:
        terms_repo = SourceTermsRepository(connection, tenant_id=tenant)
        terms_repo.save(terms)
        assert terms_repo.get(terms.terms_id, 1) == terms
        assert terms_repo.versions(terms.terms_id) == [terms]
        # another tenant neither sees nor can reference these terms
        assert SourceTermsRepository(connection, tenant_id=other).get(terms.terms_id, 1) is None

        repo = LicenseAttestationRepository(connection)
        full = _attestation(terms, tenant)
        repo.save(full)
        assert repo.by_id(full.attestation_id) == full  # set() + bbox round trip
        whole = _attestation(terms, tenant, bbox=None)
        repo.save(whole)
        assert repo.by_id(whole.attestation_id) == whole  # NULL <-> None bbox
        stored = connection.execute(
            "SELECT accepted_capabilities FROM license_attestation WHERE attestation_id = %s",
            (str(full.attestation_id),),
        ).fetchone()
        assert stored[0] == ["can_view", "can_persist_source_pixels"]  # canonical order

        legacy = _attestation(
            terms, tenant, terms_id=None, terms_version=None, accepted_capabilities=None, bbox=None
        )
        repo.save(legacy)
        assert repo.by_id(legacy.attestation_id) == legacy  # NULL <-> None, never an empty array

        # divergent hash: the composite FK must reject it
        with pytest.raises(psycopg.errors.ForeignKeyViolation), connection.transaction():
            repo.save(_attestation(terms, tenant, text_hash="b" * 64))
        # nonexistent version
        with pytest.raises(psycopg.errors.ForeignKeyViolation), connection.transaction():
            repo.save(_attestation(terms, tenant, terms_version=2))
        # cross-tenant: terms of `tenant` cannot back an attestation of `other`
        with pytest.raises(psycopg.errors.ForeignKeyViolation), connection.transaction():
            repo.save(_attestation(terms, other))
        # a divergent text hash cannot be stored in source_terms.license_text_hash format
        with pytest.raises(psycopg.errors.CheckViolation), connection.transaction():
            connection.execute(
                "INSERT INTO source_terms (tenant_id, terms_id, version, text, license_text_hash, "
                "effective_from) VALUES (%s, 'x', 1, 't', 'ABC', now())",
                (tenant,),
            )
        # append-only: the runtime role has neither UPDATE nor DELETE
        for statement in (
            "UPDATE source_terms SET text = 'changed'",
            "DELETE FROM source_terms",
            "UPDATE license_attestation SET bbox = NULL",
            "DELETE FROM license_attestation",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege), connection.transaction():
                connection.execute(statement)
