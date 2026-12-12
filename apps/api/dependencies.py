"""Ponto único para conectar a autenticação OIDC do FOUND-0051.

Até essa integração, as dependências retornam 401 por padrão. A inicialização
local da API pode habilitar uma identidade de teste restrita a loopback.
"""

from dataclasses import dataclass
from secrets import randbits
from time import time_ns
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request


def new_uuid7() -> UUID:
    # RFC 9562 UUIDv7 on Python 3.12: timestamp, version, variant and random bits.
    milliseconds = time_ns() // 1_000_000
    return UUID(
        int=(milliseconds << 80) | (7 << 76) | (randbits(12) << 64) | (2 << 62) | randbits(62)
    )


@dataclass(frozen=True, slots=True)
class Principal:
    principal_id: str
    organization_id: str


_DEV_LOCAL_PRINCIPAL = Principal("dev-local", "dev-local")
_LOOPBACK_PEERS = frozenset({"127.0.0.1", "::1", "::ffff:127.0.0.1", "::ffff:7f00:1"})


async def get_principal(request: Request) -> Principal:
    if (
        getattr(request.state, "dev_local_auth", False)
        and request.client is not None
        and request.client.host in _LOOPBACK_PEERS
    ):
        return _DEV_LOCAL_PRINCIPAL
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})


async def get_tenant(principal: Annotated[Principal, Depends(get_principal)]) -> str:
    return principal.organization_id
