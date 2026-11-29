"""Ponto único para conectar a autenticação OIDC do FOUND-0051.

Até essa integração, as dependências retornam 401 em produção. Somente os
testes as substituem por contexto de servidor com dependency_overrides.
"""

from dataclasses import dataclass

from fastapi import HTTPException


@dataclass(frozen=True, slots=True)
class Principal:
    principal_id: str
    organization_id: str


async def get_tenant() -> str:
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})


async def get_principal() -> Principal:
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})
