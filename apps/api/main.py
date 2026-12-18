"""Composition root FastAPI com healthcheck, OpenAPI e tratamento global de erros.

Host/porta vêm de variáveis de ambiente (API_HOST/API_PORT); nenhum segredo é lido ou embutido.
"""

from __future__ import annotations

import logging
import os
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from http import HTTPStatus
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException

from apps.api.geo_1203_quick_edit_wiring import configure_quick_edit
from apps.api.geo_1603_publication_wiring import configure_overlay_publication
from apps.api.routes.geo_0201_configurar_fastapi import API_VERSION, router
from apps.api.routes.geo_0204_endpoints_de_projeto import router as projects_router
from apps.api.routes.geo_0205_endpoints_de_fonte_de_dados import router as data_sources_router
from apps.api.routes.geo_0206_runregistry_e_estrutura_de_artefatos import router as runs_router
from apps.api.routes.geo_0403_bloqueio_server_side import EDIT_UNAVAILABLE, submit_edit
from apps.api.routes.geo_0403_bloqueio_server_side import router as edit_router
from apps.api.routes.geo_0489_cenario import router as scenario_router
from apps.api.routes.geo_0604_cortar_overlay_em_tiles_xyz import router as overlay_tiles_router
from apps.api.routes.geo_0701_cache_aoi import expire_on_startup
from apps.api.routes.geo_0701_cache_aoi import router as aoi_cache_router
from apps.api.routes.geo_0901_artefatos import router as artifacts_router
from apps.api.routes.geo_0901_configurar_redis_worker import router as jobs_router
from apps.api.routes.geo_0901_previa import router as previews_router
from apps.api.routes.geo_0904_progresso_em_tempo_real import router as job_events_router
from apps.api.routes.geo_1203_quick_edit import router as quick_edit_router
from apps.api.routes.geo_1603_publicar_overlay_tiles import router as publish_overlay_router
from apps.api.routes.geo_1702_undo import router as edit_history_router
from apps.api.routes.geo_1703_redo import router as edit_redo_router
from apps.api.routes.geo_1704_historico_visual import router as edit_remove_router
from apps.api.routes.geo_2301_export_png import router as export_png_router
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from contexts.storage.application.geo_0901_expiracao_de_artefatos import parse_retention_days

PROBLEM_MEDIA_TYPE = "application/problem+json"
_LOGGER = logging.getLogger("uvicorn.error")


def problem_response(
    status: int,
    code: str,
    title: str,
    detail: str,
    headers: Mapping[str, str] | None = None,
    *,
    correlation_id: str | None = None,
) -> JSONResponse:
    problem = ProblemDetails(
        type=f"urn:geosim:problem:v1:{code.lower()}",
        status=status,
        code=code,
        title=title,
        detail=detail,
        correlation_id=correlation_id or f"cor_{uuid4().hex}",
    )
    return JSONResponse(
        problem.model_dump(),
        status_code=status,
        media_type=PROBLEM_MEDIA_TYPE,
        headers={
            key: value
            for key, value in (headers or {}).items()
            if key.lower() not in {"content-type", "content-length"}
        },
    )


async def handle_http_error(request: Request, exc: HTTPException) -> Response:
    status = exc.status_code
    if not 400 <= status <= 599:
        return await http_exception_handler(request, exc)
    title = HTTPStatus(status).phrase if status in HTTPStatus else "HTTP Error"
    is_edit = request.scope.get("endpoint") is submit_edit
    detail = EDIT_UNAVAILABLE if is_edit and status == 501 else title
    return problem_response(
        status,
        f"HTTP_{status}",
        title,
        detail,
        exc.headers,
        correlation_id=getattr(request.state, "correlation_id", None) if is_edit else None,
    )


async def handle_validation_error(request: Request, exc: RequestValidationError) -> Response:
    if request.scope.get("endpoint") is submit_edit and any(
        error["type"] == "extra_forbidden" for error in exc.errors()
    ):
        return await handle_http_error(request, HTTPException(status_code=403))
    return problem_response(
        422,
        "VALIDATION_FAILED",
        "Requisição inválida",
        "Um ou mais campos não atendem ao contrato.",
    )


async def handle_internal_error(_request: Request, _exc: Exception) -> Response:
    return problem_response(
        500, "INTERNAL_ERROR", "Erro interno", "Não foi possível processar a requisição."
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[dict[str, bool | int]]:
    retention_days = parse_retention_days(os.environ.get("GEO_JOB_ARTIFACT_RETENTION_DAYS"))
    dev_local_auth = getattr(app.state, "dev_local_auth", None)
    if dev_local_auth is None:
        if os.environ.get("GEO_DEV_LOCAL_AUTH") == "1":
            raise RuntimeError("Para o modo local, use python -m apps.api.main.")
        dev_local_auth = False
    if dev_local_auth:
        _LOGGER.warning("modo de desenvolvimento local ATIVO; não usar em servidor")
    configure_quick_edit(app.state, os.environ)
    expire_on_startup()  # GEO-0701: expire idle AOI cache entries when the API starts
    yield {"dev_local_auth": dev_local_auth, "job_artifact_retention_days": retention_days}


app = FastAPI(
    lifespan=lifespan,
    title="Geo Simulation API",
    version=API_VERSION,
    exception_handlers={
        HTTPException: handle_http_error,
        RequestValidationError: handle_validation_error,
        Exception: handle_internal_error,
    },
    responses={
        "default": {
            "description": "Erro HTTP conforme RFC 9457",
            "content": {PROBLEM_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}},
        },
    },
)
configure_overlay_publication(app)
app.include_router(router)
app.include_router(edit_history_router, prefix="/api/v1")
app.include_router(edit_redo_router, prefix="/api/v1")
app.include_router(edit_remove_router, prefix="/api/v1")
app.include_router(router, prefix="/api/v1")
app.include_router(router, prefix="/v1")
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(projects_router, prefix=prefix)
    app.include_router(scenario_router, prefix=prefix)
    app.include_router(export_png_router, prefix=prefix)
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(data_sources_router, prefix=prefix)
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(runs_router, prefix=prefix)
    app.include_router(edit_router, prefix=prefix)
    app.include_router(quick_edit_router, prefix=prefix)
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(overlay_tiles_router, prefix=prefix)
    app.include_router(publish_overlay_router, prefix=prefix)
    app.include_router(aoi_cache_router, prefix=prefix)
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(jobs_router, prefix=prefix)
    app.include_router(job_events_router, prefix=prefix)
for prefix in ("", "/api/v1", "/v1"):
    app.include_router(previews_router, prefix=prefix)
    app.include_router(artifacts_router, prefix=prefix)


def main() -> None:
    import uvicorn

    host = os.environ.get("API_HOST", "127.0.0.1")
    dev_local_auth = os.environ.get("GEO_DEV_LOCAL_AUTH") == "1"
    if dev_local_auth and host not in {"127.0.0.1", "::1", "localhost"}:
        _LOGGER.error("Modo local exige API_HOST em loopback (IPv4, IPv6 ou localhost).")
        raise SystemExit(1)

    app.state.dev_local_auth = dev_local_auth
    try:
        # No modo local, o Uvicorn deve manter o endereço do peer TCP no scope ASGI.
        uvicorn.run(
            app,
            host="127.0.0.1" if dev_local_auth and host == "localhost" else host,
            port=int(os.environ.get("API_PORT", "8000")),
            proxy_headers=not dev_local_auth,
        )
    finally:
        del app.state.dev_local_auth


if __name__ == "__main__":
    main()
