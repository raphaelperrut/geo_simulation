"""Endpoints HTTP de fontes de dados do Catalog (GEO-0205)."""

import os
from ipaddress import IPv6Address, ip_address
from pathlib import Path
from secrets import randbits
from time import time_ns
from typing import Annotated
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0205_endpoints_de_fonte_de_dados import (
    DataSourceResponse,
    LocalMosaicCreate,
    RemoteSourceCreate,
    SourcePolicyResponse,
)
from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.domain.data_source import DataSource, DomainError, Scope, SourceKind
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)

router = APIRouter(prefix="/data-sources", tags=["data-sources"])
_uow = UnitOfWork(TransactionManager(ConnectionFactory(TenantResolver())))

Tenant = Annotated[str, Depends(get_tenant)]
AuthenticatedPrincipal = Annotated[Principal, Depends(get_principal)]


def _new_source_id() -> UUID:
    # RFC 9562 UUIDv7: timestamp de 48 bits, versão, 12 bits aleatórios,
    # variante RFC 9562 e 62 bits aleatórios. Python 3.12 ainda não tem uuid7().
    milliseconds = time_ns() // 1_000_000
    return UUID(
        int=(milliseconds << 80) | (7 << 76) | (randbits(12) << 64) | (2 << 62) | randbits(62)
    )


def _response(source: DataSource) -> DataSourceResponse:
    return DataSourceResponse(
        data_source_id=source.data_source_id,
        kind=source.kind,
        provider_id=source.provider_id,
    )


def _register(
    payload: RemoteSourceCreate | LocalMosaicCreate,
    location: str,
    tenant: str,
    principal: Principal,
) -> DataSourceResponse:
    source_id = _new_source_id()
    try:
        source = DataSource(
            scope=Scope(tenant, principal.organization_id),
            source_id=str(source_id),
            owner_principal_id=principal.principal_id,
            kind=payload.kind,
            location=location,
            provider_policy_id=payload.provider_policy_id,
            spec=payload.to_spec(),
            data_source_id=source_id,
            provider_id=payload.provider_id,
        )
    except DomainError:
        raise HTTPException(status_code=422) from None

    with _uow.begin(tenant) as connection:
        DataSourceRepository(connection).save(source)
    return _response(source)


def _validate_remote_url(url: str) -> None:
    parsed = urlsplit(url)
    hostname = parsed.hostname
    if parsed.scheme != "https" or hostname is None:
        raise HTTPException(status_code=422)

    # Cadastro sem DNS nem fetch. O gateway de acesso valida endereços resolvidos e redireções.
    hostname = hostname.rstrip(".")
    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise HTTPException(status_code=422)
    try:
        address = ip_address(hostname)
    except ValueError:
        return
    if isinstance(address, IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    if not address.is_global or address.is_multicast or address.is_reserved:
        raise HTTPException(status_code=422)


def _mosaic_location(path: str, tenant: str) -> str:
    configured_root = os.environ.get("GEO_MOSAIC_ROOT")
    relative_path = Path(path)
    if not configured_root or relative_path.is_absolute():
        raise HTTPException(status_code=422)

    try:
        data_root = Path(configured_root).resolve(strict=True)
        tenant_root = data_root / tenant
        if (
            tenant_root.parent != data_root
            or tenant_root.resolve(strict=True) != tenant_root
            or not tenant_root.is_dir()
        ):
            raise HTTPException(status_code=422)

        candidate = tenant_root
        for part in relative_path.parts:
            candidate /= part
            if candidate.is_symlink():
                raise HTTPException(status_code=422)
        canonical = candidate.resolve().relative_to(tenant_root)
        if not canonical.parts:
            raise HTTPException(status_code=422)
        return canonical.as_posix()
    except (OSError, RuntimeError, ValueError):
        raise HTTPException(status_code=422) from None


@router.get("", response_model=list[DataSourceResponse])
def list_data_sources(
    tenant: Tenant,
    principal: AuthenticatedPrincipal,
    kind: SourceKind | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0, le=10_000)] = 0,
) -> list[DataSourceResponse]:
    with _uow.begin(tenant) as connection:
        sources = DataSourceRepository(connection).list_sources(
            tenant, principal.organization_id, kind=kind, limit=limit, offset=offset
        )
        return [_response(source) for source in sources]


@router.post("/remote", status_code=201, response_model=DataSourceResponse)
def register_remote_source(
    payload: RemoteSourceCreate, tenant: Tenant, principal: AuthenticatedPrincipal
) -> DataSourceResponse:
    _validate_remote_url(payload.url)
    return _register(payload, payload.url, tenant, principal)


@router.post("/local-mosaic", status_code=201, response_model=DataSourceResponse)
def register_local_mosaic(
    payload: LocalMosaicCreate, tenant: Tenant, principal: AuthenticatedPrincipal
) -> DataSourceResponse:
    return _register(payload, _mosaic_location(payload.path, tenant), tenant, principal)


@router.get("/{source_id}/policy", response_model=SourcePolicyResponse)
def read_source_policy(
    source_id: UUID, tenant: Tenant, principal: AuthenticatedPrincipal
) -> SourcePolicyResponse:
    scope = Scope(tenant, principal.organization_id)
    with _uow.begin(tenant) as connection:
        source = DataSourceRepository(connection).open(scope, source_id)
    if source is None:
        raise HTTPException(status_code=404)
    return SourcePolicyResponse(
        provider_policy_id=source.provider_policy_id,
        provider_id=source.provider_id,
        license_text_hash=source.license_text_hash,
    )
