"""Schemas HTTP de healthcheck e erros públicos (GEO-0201)."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Resposta do healthcheck: estado, versão da API e timestamp UTC (RFC 3339)."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"]
    version: str
    timestamp: AwareDatetime


class ProblemDetails(BaseModel):
    """Resposta HTTP de erro conforme FOUND-0051 (RFC 9457)."""

    model_config = ConfigDict(extra="forbid")

    type: str = Field(pattern=r"^urn:geosim:problem:v[0-9]+:[a-z][a-z0-9_.-]*$")
    title: str = Field(max_length=200)
    status: int = Field(ge=400, le=599)
    code: str = Field(pattern=r"^[A-Z][A-Z0-9_]*$")
    correlation_id: str = Field(pattern=r"^[a-z]{2,6}_[0-9A-Za-z]{8,64}$")
    detail: str = Field(max_length=500)
    retryable: bool = False
