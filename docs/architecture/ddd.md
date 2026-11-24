# DDD, bounded contexts e ports/adapters

- **Issue:** GEO-0002 (#132), ocorrência `GEO-0002@0.3`
- **Natureza:** guia de leitura para quem implementa. Resume a arquitetura aprovada (ADR-041) e **não cria decisões novas**. A fonte normativa é `03-architecture/ddd/` e `03-architecture/DEPENDENCY_RULES.md`; em caso de divergência, prevalecem os documentos normativos.
- **Mapa de relações entre contextos:** [`context-map.md`](context-map.md)

## 1. Princípios

DDD (context-first), ports/adapters, base imutável, overlay reversível, API-first e separação real/sintético.

## 2. Bounded contexts

Todo dado de negócio tem exatamente um contexto owner. Integrações carregam snapshots e IDs e nunca transferem ownership implícito.

| Contexto | Tipo | Aggregates principais | Responsabilidade |
|---|---|---|---|
| Identity | generic | Organization; Membership | Autenticar subject externo, manter organizações, memberships e autorização contextual. |
| Projects | supporting | Project; Scene | Organizar o trabalho do usuário, sem possuir bytes raster nem histórico de execução. |
| Catalog | supporting | DataSource; ProviderPolicy; LicenseAttestation; EditCase; Template | Catalogar fontes, permissões, casos de edição, templates e elegibilidade. |
| Raster | core | RasterDataset; RasterVersion; TilePyramid | Semântica geoespacial, grid, patches, COG, tiling e composição raster. |
| Editing | core | EditSession; EditRevision | Intenção, máscara, guidance, revisão, preview, aceite e histórico reversível. |
| Segmentation | core | SegmentationRun; ClassificationRun; VectorizationRun | Selecionar, classificar e vetorizar feições sem alterar diretamente Projects ou Raster. |
| AI | supporting | ModelRegistration; Capability; RoutingPolicy; PromptBundle | Normalizar modelos, capacidades, prompts, roteamento e invocação de backends. |
| Storage | generic | Artifact; ArtifactRelation; RetentionPolicy | Artefatos imutáveis, hashes, lineage, retenção e referências a objetos. |
| Processing | supporting | WorkflowRun; ExecutionPlan; Operation; Job; ComputeBudget | Orquestrar processos, jobs, retries, quotas, quality gates, exportação e publicação. |
| Analysis | core | AnalysisRun; ChangeAnalysis | Índices, medidas, operações espaciais, comparação e relatórios analíticos. |

Dados, eventos e linguagem de cada contexto: `03-architecture/ddd/BOUNDED_CONTEXTS.md` e `CONTEXT_DATA_OWNERSHIP.md`.

### O que não é Bounded Context

`frontend`, `backend`, `geo`, `ai-ml`, `jobs`, `storage engine`, `worker-cpu` e `worker-gpu` não são contextos. UI, backend, CI, release e infraestrutura são mecanismos de entrega ou plataforma. Observabilidade, segurança, CI/CD, audit read model e API gateway são capacidades de **PLATFORM**, escopo transversal que não é Bounded Context.

Esta issue (GEO-0002) é `delivery_or_platform`: não tem Bounded Context primário (`N/A`) nem impactado.

### Onde cada coisa vive no monorepo

| Diretório | Papel |
|---|---|
| `contexts/<contexto>/` | Código do bounded context (domain, application, adapters, infrastructure). |
| `platform/` | Capacidades transversais e pacotes compartilhados (`architecture`, `contracts-kernel`, `geo-primitives`, `observability`, `security`, `test-harness`). |
| `apps/` | Composition roots e adapters de entrega (API, web, workers). Não contêm regra de negócio. |

## 3. Regra de dependência do domínio

Direção interna de cada contexto:

```text
interfaces/adapters → application → domain
infrastructure ────────────────┘
```

- `domain` depende somente da biblioteca padrão e do Shared Kernel mínimo aprovado.
- `application` depende do próprio `domain` e dos ports locais.
- Adapters e infraestrutura dependem de ports e de frameworks/SDKs. O domínio nunca depende deles.
- **Regra entre contextos:** `domain` e `application` de um contexto **não importam** `domain` nem `application` de outro. A integração usa port local, contrato publicado (`contracts-public`), API, evento versionado e outbox.
- Apps e workers são composition roots/adapters.
- Raster não importa FastAPI, Celery, UI ou runtime de IA. AI não vaza tipos do runtime. Storage não interpreta regra de edição, segmentação, análise ou política de fonte. Processing coordena, mas não altera aggregates alheios.
- Frontend consome contratos públicos e não replica autorização vinculante.

**Shared Kernel permitido:** `TenantId`, `OrganizationId`, `ProjectId`, `CorrelationId`, `EventEnvelope`, `Money/Duration` quando necessários, e primitives geoespaciais estáveis (`CRSRef`, `Bounds`, `AffineTransform`). Ampliar exige ADR.

**Proibido (exemplos):** Editing importar entity/repository de Raster; Processing atualizar tabela de Editing; transação ACID atravessando schemas de contextos; pacote `shared/common/utils` com regras de mais de um contexto; regra de negócio em rota, componente UI, migration ou script.

Cada contexto tem schema lógico, migrations e credencial de escrita próprios. Referências cruzadas são IDs, sem foreign key física entre schemas.

Verificação automática: `tools/architecture/check_dependencies.py` (executada em `make test`).

## 4. Ports e adapters

Port é a interface definida **no contexto que a consome**. Adapter é a implementação, na borda, que isola frameworks e sistemas externos (Anti-Corruption Layer). Os adapters abaixo são os listados como ACL obrigatória em `03-architecture/ddd/CONTEXT_MAP.md`.

| Contexto dono do port | Adapter / sistema externo isolado |
|---|---|
| Identity | Keycloak/OIDC |
| Catalog | WMS/WMTS/XYZ/STAC/HTTP e provedores externos |
| Raster | GDAL/Rasterio/PROJ |
| AI | Qwen, SAM, LaMa, SDXL, PowerPaint, Text2Earth e demais runtimes |
| Processing | Celery/Redis e futuros schedulers |
| Storage | S3/MinIO/filesystem allowlisted |
| Apresentação (sem regra de domínio) | MapLibre, Terra Draw, web e QGIS |

Ports entre contextos (consumo de linguagem publicada, nunca import de domínio):

| Port | Definido por | Implementado por (adapter) |
|---|---|---|
| Artifact Storage | Raster (e demais produtores) | adapter para a Artifact API de Storage |
| Route decision / invocation | Processing (consumidor) | adapter para o Open Host Service de AI |
| Comandos `RequestEditExecution`, `RequestSegmentationExecution`, `RequestAnalysisExecution` | Processing (Published Language) | adapters de Editing, Segmentation e Analysis |
| Janela/patch/bandas de raster | Editing, Segmentation, Analysis (ACL local) | adapter para a API de Raster |

A matriz completa por par de contextos está em `03-architecture/ddd/CONTEXT_INTEGRATION_MATRIX.csv`. A nomenclatura final dos ports de cada contexto nasce nas issues de implementação do contexto.

## 5. Como usar

- Regra de negócio: `contexts/<contexto>/domain`.
- Caso de uso: `contexts/<contexto>/application`.
- Rota HTTP, worker, UI e banco: adapters ou composition roots, sem regra de negócio.
- Precisa de dado de outro contexto: crie um port local e consuma contrato publicado ou evento.
- Fluxo que atravessa três ou mais contextos: process manager em Processing.
