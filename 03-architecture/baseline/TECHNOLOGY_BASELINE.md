# Baseline tecnológico aprovado

**Status:** arquitetura e requisitos aprovados; implementação fundacional A0.1 pronta para autorização do Owner; funcionalidades de produto bloqueadas até `A0_EXIT PASS`  
**Data original:** 2026-07-11  
**Ratificação da Fase A:** 2026-07-15  
**Revalidação da Fase D:** 2026-07-15  
**Regra:** alterações exigem ADR substituto aceito.

## Plataforma e monorepo

- Monorepo normativo conforme ADR-011: `apps/web`, `apps/api`, `apps/worker-cpu`, `apps/worker-gpu` e packages de domínio/aplicação/contratos/geo/raster/vector/análise/IA/observabilidade/harness. Tooling: `pnpm` + Turborepo para TypeScript; `uv` para Python.
- Interface operacional: Makefile.
- CI: GitHub Actions.
- Runtime base: Python 3.12; Node.js LTS compatível com a versão fixada no repositório.
- Desenvolvimento e primeira implantação: Docker Compose.

## Frontend

- Next.js, React e TypeScript estrito.
- MapLibre GL JS como engine cartográfica.
- Terra Draw para AOI e geometrias editáveis.
- Canvas raster próprio sobreposto ao mapa para máscara/pintura.
- TanStack Query para estado remoto; Zustand para estado local.
- React Hook Form + Zod.
- Vitest, React Testing Library e Playwright.

## Backend e contratos

- FastAPI, Pydantic v2, SQLAlchemy 2, Alembic e psycopg 3.
- API versionada em `/api/v1` e OpenAPI 3.1.
- Domínio Python desacoplado da API e de adapters.
- API coordena; processamento pesado ocorre em workers.

## Dados, storage e filas

- PostgreSQL 17 + PostGIS.
- Objetos binários em API S3; MinIO no desenvolvimento/local.
- Ativos-fonte imutáveis; resultados como novos artefatos com SHA-256.
- Celery + Redis, com filas separadas para CPU, GPU, exportação, análise e manutenção.
- Progresso por Server-Sent Events; polling como fallback.

## Geoespacial

- Raster: GDAL, Rasterio, PyProj, NumPy, rio-cogeo, rio-tiler/TiTiler.
- Vetor: Shapely, GeoPandas, Pyogrio, PostGIS e scikit-image.
- COG como formato canônico de publicação raster.
- GeoJSON na API; GeoPackage e FlatGeobuf em exportação; Shapefile apenas por compatibilidade.
- Tiles de COG sob demanda; não pré-gerar pirâmides para todo raster.

## Identidade e autorização

- Keycloak com OpenID Connect/OAuth 2.0.
- Papéis canônicos: `platform_admin` no escopo da plataforma; `owner`, `admin`, `project_manager`, `editor`, `analyst`, `viewer` no escopo de organização/projeto.
- Autorização também considera organização, projeto, propriedade, política da fonte e operação.

## IA

- PyTorch + CUDA em workers GPU separados.
- Qwen-Image-Edit como backend principal de edição por instrução, com checkpoint/revisão/licença congelados após gate técnico.
- SAM 3 como backend principal de segmentação; SAMGeo como adapter geoespacial.
- LaMa como backend especializado para remoção e cleanup; IOPaint apenas como referência/validação.
- SDXL Inpainting + ControlNet via Hugging Face Diffusers para edição guiada por geometria.
- PowerPaint e Text2Earth permanecem experimentais até aprovação em benchmark e licença.
- Router determinístico por operação/política; sem LLM escolhendo backend no MVP.
- ComfyUI pode ser usado em experimentação, não como runtime produtivo.

## Observabilidade e implantação

- OpenTelemetry, Prometheus, Grafana e logs JSON com `structlog`.
- Traefik como reverse proxy.
- Kubernetes fora do MVP; adoção apenas por evidência operacional.

## Decisões descartadas como padrão

OpenLayers, Redux Toolkit, RQ/ARQ/Dramatiq, autenticação própria, blobs raster no PostgreSQL, ComfyUI produtivo, ONNX Runtime inicial, Kubernetes no MVP, WebSocket obrigatório, Shapefile interno, tiles pré-gerados universalmente e roteamento de modelo por LLM.

## Gates ainda obrigatórios

A arquitetura e a baseline de requisitos estão decididas. A implementação da fundação pode começar pelo A0.1 após autorização do Owner; a implementação funcional de produto só pode começar após A0.1–A0.4 `PASS`. Também não se presume:

1. checkpoint exato do Qwen: validar licença, hash, VRAM, CUDA/PyTorch e qualidade nas imagens-alvo;
2. integração SAM 3–SAMGeo: provar por spike e, se necessário, implementar adapter próprio;
3. PowerPaint/Text2Earth: só promover após benchmark reproduzível e licença compatível;
4. Google Satellite e demais fontes externas: uso, captura, processamento, retenção e exportação dependem de validação jurídica e técnica específica da fonte.

## Ratificação ADR definitiva — Fase D

Esta baseline é detalhada pelos ADRs 042–076. Tecnologias não definem bounded contexts. Em especial: FastAPI é adapter do control plane (ADR-042); PostgreSQL/PostGIS é system of record relacional, não storage de blobs (ADR-043); tiles/previews são adapters derivados (ADR-052); PyTorch/CUDA executa em inference workers isolados (ADR-070); configuração, release e scaling seguem ADR-063/064/068; cliente web e toolchain seguem ADR-073/074; contrato vetorial e entrega publicada seguem ADR-075/076.
