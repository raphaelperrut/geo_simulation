"""GEO-0402: SourceTerms repository (append-only: INSERT/SELECT, never UPDATE/DELETE).

``tenant_id`` is the adapter's authenticated scope, never part of the domain value or of any
request body; the composite foreign key keeps attestations from pointing at other tenants' terms.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol

from contexts.catalog.domain.source_terms import SourceTerms

_COLUMNS = "terms_id, version, text, license_text_hash, effective_from"


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


def _when(value: Any) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(str(value))


class SourceTermsRepository:
    def __init__(self, connection: Connection, *, tenant_id: str) -> None:
        if not isinstance(tenant_id, str) or not tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        self._connection = connection
        self._tenant_id = tenant_id

    def save(self, terms: SourceTerms) -> None:
        """Insert one version; the hash must be valid and an existing version is never rewritten."""
        terms.require_valid()
        self._connection.execute(
            f"INSERT INTO source_terms (tenant_id, {_COLUMNS}) VALUES (%s, %s, %s, %s, %s, %s)",
            (
                self._tenant_id,
                terms.terms_id,
                terms.version,
                terms.text,
                terms.license_text_hash,
                terms.effective_from.isoformat(),
            ),
        )

    def _load(self, rows: list[Any]) -> list[SourceTerms]:
        return [
            SourceTerms(
                terms_id=r[0],
                version=r[1],
                text=r[2],
                license_text_hash=r[3],
                effective_from=_when(r[4]),
            )
            for r in rows
        ]

    def get(self, terms_id: str, version: int) -> SourceTerms | None:
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM source_terms "
            "WHERE tenant_id = %s AND terms_id = %s AND version = %s",
            (self._tenant_id, terms_id, version),
        ).fetchall()
        loaded = self._load(rows)
        return loaded[0] if loaded else None

    def versions(self, terms_id: str) -> list[SourceTerms]:
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM source_terms WHERE tenant_id = %s AND terms_id = %s "
            "ORDER BY version",
            (self._tenant_id, terms_id),
        ).fetchall()
        return self._load(rows)
