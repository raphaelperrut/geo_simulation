"""Schema da resposta do healthcheck (GEO-0201@0.1)."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Resposta do healthcheck: estado, versão da API e timestamp UTC (RFC 3339)."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"]
    version: str
    timestamp: AwareDatetime


__all__ = ["HealthResponse"]
