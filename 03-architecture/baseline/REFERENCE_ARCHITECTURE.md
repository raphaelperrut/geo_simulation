# Arquitetura de referência aprovada

**Status:** `APPROVED`  
**Architecture review:** `COMPLETE` em 2026-07-15  
**Revisões concluídas:** `ARCHITECTURE / REQUIREMENTS / DDD / ADR DEFINITIVE REVALIDATED V2`  
**Próxima etapa:** `FOUNDATION A0.1`

```text
Browser / Next.js
  ├─ MapLibre + Terra Draw + raster edit canvas
  └─ generated OpenAPI client + SSE
                 │
                 ▼
FastAPI /api/v1  ── Keycloak/OIDC + contextual authorization
  ├─ application use cases / UnitOfWork
  ├─ policy and quota gates
  ├─ repositories / Transactional Outbox
  └─ workflow planning and orchestration
       │              │                │
       ▼              ▼                ▼
PostgreSQL 17     S3/MinIO         Celery/Redis
  + PostGIS       immutable          queues
  tenant-scoped   artifacts             │
                                        ├─ worker-cpu: raster/vector/analysis/export
                                        └─ worker-gpu: AI backend adapters

Remote sources → Remote Source Gateway → Provider Policy Gate
COG → TiTiler/rio-tiler → MapLibre
Telemetry → OTel Collector → Prometheus/Grafana
Edge → Traefik
```

## Núcleo de contratos

`Artifact`, `Workflow Execution`, `Provider Policy`, `Remote Source`, `Geospatial Reference`, `PlannerResult`, `Prompt Bundle`, `Edit Case Registry`, `Template Lifecycle`, `AI Backend`, `Capability Registry`, `Routing`, `Execution Plan`, `Quality Gate` e `Model Manifest`.

## Pipeline de edição por IA — ADR-081

`User request → Kimi Planner → PlannerResult → ExecutionPlan → MaskPlan →
SAM/SAMGeo → Mask Artifact → PromptPlan → Template/Prompt Compiler →
PromptBundle → AI Router → Qwen Image Edit → Artifact/quality/lineage`.

Planning e pixels são independentes. O runtime `kimi-k3-in-c` é textual/local,
não recebe imagem e permanece `EXPERIMENTAL`; falta de referência visual retorna
`VISUAL_CONTEXT_REQUIRED`.

## Exportação visual sintética — ADR-082

`AI/composition result → export candidate → synthetic classification →
invisible watermark → C2PA claim/signing/hard binding → final bytes →
Artifact/SHA-256 → DeliveryManifest → publication/download`.

Processing coordena o gate fail-closed; Storage registra os bytes finais;
Raster preserva integridade geoespacial; UI apresenta verificador/tutorial; e
PLATFORM/security fornece signing/KMS. Watermark em pixels só se aplica a
`AI_MODIFIED_VISUAL_IMAGE`, nunca a raster analítico ou científico.

## Limites obrigatórios

- consultar `MONOREPO_LAYOUT.md`, `BOUNDARIES_CANDIDATE.md`, `DEPENDENCY_RULES.md`, `TENANCY_AND_AUTHORIZATION.md` e `WORKFLOW_AND_ARTIFACT_MODEL.md`;
- ativos raster/checkpoints ficam fora do banco relacional;
- cada ação, job, evento, artefato e log preserva o escopo de tenant/organização/projeto;
- nenhum backend, fonte ou template contorna policy gates;
- a implementação fundacional começa no A0.1 após autorização do Owner; nenhuma implementação funcional de produto começa antes de A0.1–A0.4 `PASS`.

## Topologia inicial

Docker Compose endurecido pode executar web, API, banco, Redis, MinIO, Keycloak, TiTiler e observabilidade em um host **somente na classe `PILOT_SINGLE_HOST`**. Worker GPU pode ser dedicado. Produção 99,5% exige `PRODUCTION_RESILIENT`, failure domains separados e evidências de ADR-079. Separação física não altera contratos, tenancy, lineage ou autorização.


<!-- PHASE_C_DDD_ARCH -->
## Decomposição DDD canônica

A arquitetura lógica é composta por Identity, Projects, Catalog, Raster, Editing, Segmentation, AI, Storage, Processing e Analysis. FastAPI, web, workers, filas, GDAL/Rasterio, runtimes de IA e S3/MinIO são adapters. Consulte `../ddd/README.md` e ADR-041.

## Ratificação da Fase D e emendas ADR-081–082

A topologia permanece válida e passa a ser governada pelo catálogo ADR-001–082. FastAPI/control plane: ADR-042; PostgreSQL/PostGIS: ADR-043; object model: ADR-044; versioning: ADR-048; audit: ADR-049; raster pipelines: ADR-050/051; eventos/sagas: ADR-055/056; quotas: ADR-060; inference engine: ADR-070; storage naming: ADR-071; tenant lifecycle: ADR-072; cliente web: ADR-073; toolchain: ADR-074; contrato vetorial: ADR-075; publicação/exportação: ADR-076; FinOps: ADR-077; portabilidade: ADR-078; SRE/classes de deploy: ADR-079; privacy/LGPD: ADR-080; planning semântico: ADR-081; provenance sintética detectável: ADR-082.
