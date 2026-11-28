"""Rota de healthcheck sem credencial (GEO-0201)."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter

from apps.api.schemas.geo_0201_configurar_fastapi import HealthResponse

API_VERSION = "1.0.0"

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Healthcheck da API")
def health() -> HealthResponse:
    return HealthResponse(status="ok", version=API_VERSION, timestamp=datetime.now(UTC))
