"""GEO-0203: LicenseAttestation repository (append-only: INSERT/SELECT, never UPDATE/DELETE)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from contexts.catalog.domain.provider_policy import (
    CAPABILITIES,
    BoundingPolygon,
    LicenseAttestation,
)

_COLUMNS = (
    "attestation_id, provider_policy_id, provider_id, policy_version, attested_by, attested_at, "
    "tenant_id, project_id, source_id, text_hash, valid_until, "
    "terms_id, terms_version, accepted_capabilities"
)
# bbox is read as EWKT; writes bind EWKT text (untyped literal coerced to geometry(Polygon,4326)).
_SELECT = _COLUMNS + ", ST_AsEWKT(bbox)"
_INSERT = _COLUMNS + ", bbox"


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


def _when(value: Any) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))


class LicenseAttestationRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def save(self, attestation: LicenseAttestation) -> None:
        """Attestations are immutable evidence: a repeated id is ignored, never overwritten."""
        a = attestation
        self._pending.append(
            (
                f"INSERT INTO license_attestation ({_INSERT}) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (attestation_id) DO NOTHING",
                (
                    str(a.attestation_id),
                    a.provider_policy_id,
                    a.provider_id,
                    a.policy_version,
                    a.attested_by,
                    a.attested_at.isoformat(),
                    a.tenant_id,
                    a.project_id,
                    a.source_id,
                    a.text_hash,
                    a.valid_until.isoformat() if a.valid_until else None,
                    a.terms_id,
                    a.terms_version,
                    # None (legacy) <-> NULL, never an empty array; canonical order on write.
                    None
                    if a.accepted_capabilities is None
                    else [c for c in CAPABILITIES if c in a.accepted_capabilities],
                    a.bbox.to_ewkt() if a.bbox is not None else None,
                ),
            )
        )
        self.flush()

    def _load(self, rows: list[Any]) -> list[LicenseAttestation]:
        return [
            LicenseAttestation(
                attestation_id=UUID(str(r[0])),
                provider_policy_id=r[1],
                provider_id=r[2],
                policy_version=r[3],
                attested_by=r[4],
                attested_at=_when(r[5]),  # type: ignore[arg-type]
                tenant_id=r[6],
                project_id=r[7],
                source_id=r[8],
                text_hash=r[9],
                valid_until=_when(r[10]),
                terms_id=r[11],
                terms_version=r[12],
                accepted_capabilities=None if r[13] is None else frozenset(r[13]),
                bbox=None if r[14] is None else BoundingPolygon.from_ewkt(r[14]),
            )
            for r in rows
        ]

    def by_id(self, attestation_id: UUID) -> LicenseAttestation | None:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_SELECT} FROM license_attestation WHERE attestation_id = %s",
            (str(attestation_id),),
        ).fetchall()
        loaded = self._load(rows)
        return loaded[0] if loaded else None

    get = by_id

    def find(self, *, tenant_id: str, source_id: str) -> list[LicenseAttestation]:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_SELECT} FROM license_attestation "
            "WHERE tenant_id = %s AND source_id = %s ORDER BY attested_at, attestation_id",
            (tenant_id, source_id),
        ).fetchall()
        return self._load(rows)
