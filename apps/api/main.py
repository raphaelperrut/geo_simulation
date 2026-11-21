"""Entrypoint FastAPI (GEO-0201@0.1): app, healthcheck e OpenAPI automático (/docs, /openapi.json).

Host/porta vêm de variáveis de ambiente (API_HOST/API_PORT); nenhum segredo é lido ou embutido.
"""

from __future__ import annotations

import os

from fastapi import FastAPI

from apps.api.routes.geo_0201_configurar_fastapi import API_VERSION, router

app = FastAPI(title="Geo Simulation API", version=API_VERSION)
app.include_router(router)


def main() -> None:
    import uvicorn

    uvicorn.run(
        app,
        host=os.environ.get("API_HOST", "127.0.0.1"),
        port=int(os.environ.get("API_PORT", "8000")),
    )


if __name__ == "__main__":
    main()
