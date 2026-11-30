"""Ponto único para conectar a autenticação OIDC do FOUND-0051.

Até essa integração, as dependências retornam 401 em produção. Somente os
testes as substituem por contexto de servidor com dependency_overrides.
"""

from dataclasses import dataclass
from secrets import randbits
from time import time_ns
from uuid import UUID

from fastapi import HTTPException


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


async def get_tenant() -> str:
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})


async def get_principal() -> Principal:
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})
