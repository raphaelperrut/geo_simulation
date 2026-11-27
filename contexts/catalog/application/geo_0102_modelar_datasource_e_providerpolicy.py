"""GEO-0102 application layer: local ports and use cases for DataSource/ProviderPolicy."""

from __future__ import annotations

from typing import Protocol

from contexts.catalog.domain.geo_0102_modelar_datasource_e_providerpolicy import (
    DataSource,
    ProviderPolicy,
    Scope,
)


class CrossTenantAccessError(PermissionError):
    """Raised when a caller touches a record outside its tenant/organization."""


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

    def register_source(self, caller: Scope, source: DataSource) -> DataSource:
        policy = self._repository.get_policy(caller, source.provider_policy_id)
        source.check_policy(policy)
        self._repository.save_source(caller, source)
        return source
