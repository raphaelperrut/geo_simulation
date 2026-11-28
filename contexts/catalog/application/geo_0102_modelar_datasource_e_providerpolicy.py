"""GEO-0102 application layer: local ports and use cases for DataSource/ProviderPolicy."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Protocol

from contexts.catalog.domain.data_source import CrossTenantAccessError, DataSource, Scope
from contexts.catalog.domain.provider_policy import LicenseAttestation, ProviderPolicy

__all__ = [
    "CatalogRepository",
    "CatalogService",
    "CrossTenantAccessError",
    "NotFoundError",
]


class NotFoundError(LookupError):
    pass


class CatalogRepository(Protocol):
    """Local port; the caller scope is explicit and checked by the adapter."""

    def save_policy(self, caller: Scope, policy: ProviderPolicy) -> None: ...

    def get_policy(self, caller: Scope, policy_id: str) -> ProviderPolicy: ...

    def save_source(self, caller: Scope, source: DataSource) -> None: ...

    def get_source(self, caller: Scope, source_id: str) -> DataSource: ...


class CatalogService:
    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def register_policy(self, caller: Scope, policy: ProviderPolicy) -> ProviderPolicy:
        self._repository.save_policy(caller, policy)
        return policy

    def register_source(
        self,
        caller: Scope,
        source: DataSource,
        at: datetime,
        attestation: LicenseAttestation | None = None,
        *,
        authenticated_principal_id: str | None = None,
        authorized_project_id: str | None = None,
    ) -> DataSource:
        """Register a source using the authenticated call context and stored terms digest."""
        policy = self._repository.get_policy(caller, source.provider_policy_id)
        try:
            registered = self._repository.get_source(caller, source.source_id)
        except NotFoundError:
            registered = None
        expected_text_hash = None
        if registered is not None and (
            registered.data_source_id,
            registered.provider_policy_id,
            registered.provider_id,
        ) == (source.data_source_id, source.provider_policy_id, source.provider_id):
            expected_text_hash = registered.license_text_hash

        source = replace(source, license_text_hash=expected_text_hash)
        source.check_policy(
            policy,
            at,
            attestation,
            authenticated_principal_id=authenticated_principal_id,
            authorized_project_id=authorized_project_id,
        )
        self._repository.save_source(caller, source)
        return source
