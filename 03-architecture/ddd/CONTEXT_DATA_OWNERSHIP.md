# Bounded Contexts, ownership e boundaries

**Status:** `REMEDIATED_BY_WRITER / AWAITING_REREVIEW`

**Ocorrência:** `FOUND-0003@A0.1`

**Decisão canônica:** ADR-041

**Escopo da ocorrência:** `PLATFORM / cross_context_foundation` — sem Bounded
Context primário e sem ownership de dados de negócio.

Este documento materializa o registry canônico de Bounded Contexts, ownership,
dependências, relações cross-context e mappings de paths. Ele não implementa
código funcional, enforcement de imports/ciclos, skeleton de domínio/aplicação,
reorganização de testes ou harness arquitetural.

## Autoridades e termos

ADR-041 e as fontes da Fase C permanecem autoridades. Em conflito, este
documento deve ser corrigido; ele não cria contexto, aggregate, contrato,
evento, path ou owner novo.

Os termos abaixo não são intercambiáveis:

| Termo | Significado neste modelo |
|---|---|
| Bounded Context | fronteira de linguagem, invariantes, dados e ciclo de mudança |
| package ou módulo | unidade física dentro de `/contexts/<context>/`; não cria contexto |
| camada | `domain`, `application`, `adapters`, `contracts-public` ou `tests` dentro do contexto |
| disciplina técnica | frontend, backend, geospatial, AI/ML, security, privacy, QA ou DevOps |
| serviço | processo de deploy ou adapter; não é owner de aggregate por existir separadamente |
| superfície operacional | UI, API, workers, CI/CD, observabilidade e infraestrutura |
| owner de domínio | Bounded Context que controla linguagem, invariantes e aggregates |
| owner de path | contexto ou papel transversal autorizado a alterar o path |
| owner técnico | contexto responsável pela implementação e evolução técnica de sua boundary |
| owner documental | papel `Architect` para este registry DDD, conforme o file plan |
| Owner humano | autoridade de escopo, exceção e risco; não é inferido por este registry |
| CODEOWNERS handle | handle remoto real usado para roteamento; atualmente `@raphaelperrut` |

`Architect`, `PLATFORM`, `QA` e os nomes dos contextos são papéis/owners
operacionais, não colaboradores ou handles inventados. O handle único do modo
solo não elimina os owners de domínio, técnicos, documentais e de path.

## Registry canônico

Existem exatamente dez Bounded Contexts:

| ID | Nome | Tipo | Responsabilidade | Capacidades representativas |
|---|---|---|---|---|
| `identity` | Identity | generic | Autenticar subject externo, manter organizações, memberships e autorização contextual. | CreateOrganization; GrantMembership; RevokeMembership; Authorize |
| `projects` | Projects | supporting | Organizar o trabalho do usuário sem possuir bytes raster nem histórico de execução. | CreateProject; CreateScene; AttachLayerReference; GetSceneComposition |
| `catalog` | Catalog | supporting | Catalogar fontes, policies, licenças, edit cases, templates e elegibilidade. | RegisterSource; AttestLicense; ApproveTemplate; EvaluateProviderPolicy |
| `raster` | Raster | core | Preservar semântica geoespacial, grid, versões, patches, COG, tiling e composição raster. | RegisterRaster; PreparePatch; BuildTilePyramid; ComposeOverlay; ReadWindow |
| `editing` | Editing | core | Controlar intenção, AOI, máscara, guidance, revisão, preview, aceite e histórico reversível. | StartEditSession; RequestEdit; AcceptRevision; RevertRevision |
| `segmentation` | Segmentation | core | Selecionar, classificar e vetorizar feições com lifecycle próprio. | RequestSegmentation; CorrectClassification; VectorizeResult |
| `ai` | AI | supporting | Normalizar modelos, capabilities, prompts, routing e invocação de backends. | RegisterModel; PublishCapability; DecideRoute; BuildPromptBundle |
| `storage` | Storage | generic | Registrar artefatos imutáveis, object refs, hashes, lineage e retenção. | RegisterArtifact; LinkArtifact; ApplyRetention; ResolveArtifact |
| `processing` | Processing | supporting | Orquestrar workflows, jobs, retries, quotas, quality gates, exportação e publicação. | PlanWorkflow; QueueJob; RequestCancel; ReserveCompute; RequestExport |
| `analysis` | Analysis | core | Executar índices, medidas, operações espaciais, comparação e relatórios analíticos. | RequestAnalysis; CompareVersions; IssueReport |

`PLATFORM` não integra essa lista e não é Bounded Context.

## Dados, aggregates, contratos, eventos e paths

Não são materializados endpoints específicos nesta ocorrência. “API” abaixo
significa somente a linguagem pública producer-owned já registrada pela Fase C.

### Identity

- **Aggregates/dados:** `Organization`, `Membership`; tenant, organization,
  membership e role assignment.
- **Contratos públicos:** `IDENTITY_PUBLIC.md`.
- **Eventos:** `OrganizationCreated`, `MembershipGranted`,
  `MembershipRevoked`, `RoleChanged`.
- **Paths/packages:** `/contexts/identity/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/identity/`; schema `identity`.
- **Owners:** domínio/write/técnico/path/contrato = `Identity`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Projects

- **Aggregates/dados:** `Project`, `Scene`; project, scene, layer reference e
  reference asset reference.
- **Contratos públicos:** `PROJECTS_PUBLIC.md`.
- **Eventos:** `ProjectCreated`, `SceneCreated`, `LayerAttached`,
  `ReferenceLinked`.
- **Paths/packages:** `/contexts/projects/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/projects/`; schema `projects`.
- **Owners:** domínio/write/técnico/path/contrato = `Projects`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Catalog

- **Aggregates/dados:** `DataSource`, `ProviderPolicy`,
  `LicenseAttestation`, `EditCase`, `Template`; source descriptors, policies,
  attestations, edit cases e templates.
- **Contratos públicos:** `PROVIDER_POLICY.md`, `REMOTE_SOURCE.md`,
  `EDIT_CASE_REGISTRY.md`, `TEMPLATE_LIFECYCLE.md`, `TEMPLATE_CONTRACT.md`.
- **Eventos:** `SourceRegistered`, `SourcePolicyChanged`,
  `LicenseAttested`, `TemplateApproved`, `EditCasePublished`.
- **Paths/packages:** `/contexts/catalog/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/catalog/`; schema `catalog`.
- **Owners:** domínio/write/técnico/path/contrato = `Catalog`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Raster

- **Aggregates/dados:** `RasterDataset`, `RasterVersion`, `TilePyramid`; grid
  specification, raster metadata, patch, tile pyramid e composition
  specification.
- **Contratos públicos:** `GEOSPATIAL_REFERENCE.md`,
  `GEOSPATIAL_METADATA.md`.
- **Eventos:** `RasterRegistered`, `RasterValidated`, `PatchPrepared`,
  `OverlayComposed`, `TilePyramidBuilt`.
- **Paths/packages:** `/contexts/raster/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/raster/`; schema `raster`.
- **Owners:** domínio/write/técnico/path/contrato = `Raster`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Editing

- **Aggregates/dados:** `EditSession`, `EditRevision`; AOI, mask, guidance,
  edit operation, revision e acceptance.
- **Contratos públicos:** `EDITING_PUBLIC.md`.
- **Eventos:** `EditSessionStarted`, `EditRequested`,
  `EditRevisionCreated`, `EditAccepted`, `EditReverted`.
- **Paths/packages:** `/contexts/editing/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/editing/`; schema `editing`.
- **Owners:** domínio/write/técnico/path/contrato = `Editing`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Segmentation

- **Aggregates/dados:** `SegmentationRun`, `ClassificationRun`,
  `VectorizationRun`; selection request, segmentation mask, class schema,
  classified raster reference e vector result reference.
- **Contratos públicos:** `SEGMENTATION_PUBLIC.md`.
- **Eventos:** `SegmentationRequested`, `SegmentationCompleted`,
  `ClassificationCorrected`, `VectorizationCompleted`.
- **Paths/packages:** `/contexts/segmentation/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/segmentation/`; schema `segmentation`.
- **Owners:** domínio/write/técnico/path/contrato = `Segmentation`;
  documental do registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### AI

- **Aggregates/dados:** `ModelRegistration`, `Capability`, `RoutingPolicy`,
  `PromptBundle`; backend descriptor, model manifest, capability, route
  decision e prompt bundle.
- **Contratos públicos:** `AI_BACKEND.md`, `CAPABILITY_REGISTRY.md`,
  `MODEL_MANIFEST.md`, `PLANNER_RESULT.md`, `PROMPT_BUNDLE.md`, `ROUTING.md`.
- **Eventos:** `ModelApproved`, `CapabilityPublished`, `RouteDecided`,
  `ModelInvocationRequested`, `ModelInvocationCompleted`.
- **Paths/packages:** `/contexts/ai/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/ai/`; schema `ai`.
- **Owners:** domínio/write/técnico/path/contrato = `AI`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Storage

- **Aggregates/dados:** `Artifact`, `ArtifactRelation`, `RetentionPolicy`;
  object reference, hash dos bytes finais, media type, lineage relation,
  retention state, classificação sintética e attestations versionadas de
  C2PA/hard binding/soft binding referenciadas pelo `DeliveryManifest`.
- **Contratos públicos:** `ARTIFACTS.md`.
- **Eventos:** `ArtifactRegistered`, `ArtifactLinked`,
  `ArtifactPublished`, `ArtifactExpired`, `ArtifactDeleted`.
- **Paths/packages:** `/contexts/storage/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/storage/`; schema `storage`.
- **Owners:** domínio/write/técnico/path/contrato = `Storage`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Processing

- **Aggregates/dados:** `WorkflowRun`, `ExecutionPlan`, `Operation`, `Job`,
  `ComputeBudget`; workflow/job/task-attempt state, reservations, usage ledger
  e export/publication request. `ExportRun`/`PublicationRun` coordenam o gate
  fail-closed de provenance sintética sem assumir ownership do `Artifact`.
- **Contratos públicos:** `WORKFLOW_EXECUTION.md`, `EXECUTION_PLAN.md`,
  `JOBS.md`, `QUALITY_GATE.md`.
- **Eventos:** `WorkflowPlanned`, `JobQueued`, `JobStarted`,
  `JobProgressed`, `JobSucceeded`, `JobFailed`, `JobCancelled`,
  `ExportCompleted`.
- **Paths/packages:** `/contexts/processing/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/processing/`; schema `processing`.
- **Owners:** domínio/write/técnico/path/contrato = `Processing`; documental
  do registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

### Analysis

- **Aggregates/dados:** `AnalysisRun`, `ChangeAnalysis`; analysis definition,
  band mapping, zonal statistics, measurement e report reference.
- **Contratos públicos:** `ANALYSIS_PUBLIC.md`.
- **Eventos:** `AnalysisRequested`, `AnalysisCompleted`, `ChangeDetected`,
  `AnalysisReportIssued`.
- **Paths/packages:** `/contexts/analysis/{domain,application,adapters,contracts-public,tests}/`;
  migrations em `/migrations/analysis/`; schema `analysis`.
- **Owners:** domínio/write/técnico/path/contrato = `Analysis`; documental do
  registry = `Architect`; CODEOWNERS = `@raphaelperrut`.

## Upstream e downstream

O resumo deriva do Context Map e da matriz de integração da Fase C. “Todos”
para Identity e Storage preserva a Open Host Service/Published Language
explicitamente canônica.

| Contexto | Upstream | Downstream |
|---|---|---|
| Identity | nenhum | todos os demais contextos |
| Projects | Identity; Catalog; Storage | Editing |
| Catalog | Identity | Projects; Editing; AI |
| Raster | Identity | Editing; Segmentation; Analysis |
| Editing | Identity; Catalog; Projects; Raster; Storage | Processing |
| Segmentation | Identity; Raster; Storage | Processing |
| AI | Identity; Catalog | Processing |
| Storage | Identity; Processing | todos os produtores/consumidores |
| Processing | Identity; Editing; Segmentation; Analysis; AI | Storage |
| Analysis | Identity; Raster; Storage | Processing |

## Relações cross-context publicadas

| Upstream | Downstream | Modo | Linguagem publicada | Relação DDD |
|---|---|---|---|---|
| Identity | Projects | sync+event | AuthorizationDecision.v1; MembershipGranted.v1 | OHS/PL |
| Identity | Processing | sync+event | AuthorizationDecision.v1; OrganizationCreated.v1 | OHS/PL |
| Catalog | Projects | sync+event | SourceDescriptor.v1; SourceRegistered.v1 | Customer–Supplier |
| Catalog | Editing | sync+event | EditCaseDescriptor.v1; TemplateApproved.v1 | Customer–Supplier |
| Catalog | AI | sync+event | TemplateSnapshot.v1; ProviderDecision.v1 | Customer–Supplier |
| Projects | Editing | sync+event | SceneDescriptor.v1; SceneChanged.v1 | Customer–Supplier |
| Raster | Editing | sync+event | GridSpec.v1; PatchDescriptor.v1; RasterValidated.v1 | Conformist+ACL |
| Raster | Segmentation | sync | RasterWindowPort.v1; GridSpec.v1 | Conformist+ACL |
| Raster | Analysis | sync | BandDescriptor.v1; RasterWindowPort.v1 | Conformist+ACL |
| Editing | Processing | command+event | RequestEditExecution.v1; EditRequested.v1 | Published Language |
| Segmentation | Processing | command+event | RequestSegmentationExecution.v1 | Published Language |
| Analysis | Processing | command+event | RequestAnalysisExecution.v1 | Published Language |
| AI | Processing | sync+event | RouteDecision.v1; ModelInvocationSpec.v1 | OHS/PL |
| Processing | Storage | sync+event | ArtifactRegistration.v1; ArtifactRegistered.v1 | Customer–Supplier |
| Storage | Projects | sync+event | ArtifactDescriptor.v1 | OHS/PL |
| Storage | Editing | sync+event | ArtifactDescriptor.v1 | OHS/PL |
| Storage | Segmentation | sync+event | ArtifactDescriptor.v1 | OHS/PL |
| Storage | Analysis | sync+event | ArtifactDescriptor.v1 | OHS/PL |

Relações são consumo de linguagem publicada, nunca autorização para importar
internals ou escrever schema alheio.

## Dependências permitidas

- dentro de um contexto:
  `interfaces/adapters → application → domain`;
- `application` importa somente o próprio `domain` e ports locais;
- adapter implementa port pertencente ao consumidor;
- integração síncrona usa port/API/contrato publicado;
- integração assíncrona usa evento versionado e outbox;
- referência cross-context usa ID opaco ou snapshot imutável;
- read model composto é descartável e read-only;
- Processing coordena workflows com estado próprio, sem assumir invariantes dos
  participantes.

## Dependências proibidas

- import de `domain` ou `application` entre contextos;
- write, foreign key, trigger, cascade ou transação ACID cross-schema;
- domínio/aplicação dependente de UI, FastAPI, ORM, fila, storage SDK, engine
  geoespacial ou runtime de IA;
- Processing atualizando aggregate/tabela de outro contexto;
- UI, rota HTTP ou worker contendo regra de negócio vinculante;
- `shared`, `common`, `utils`, `helpers` ou entidade universal acumulando regra
  de mais de um contexto;
- Storage interpretando regra de Editing, Segmentation, Analysis ou Catalog;
- Catalog selecionando diretamente modelo executável e contornando AI.

Estas regras são documentais nesta ocorrência. O enforcement pertence à
FOUND-0002 e o harness à FOUND-0010.

## Primary context e ocorrências cross-context

- dado, aggregate, schema, contrato e evento têm exatamente um contexto owner;
- ocorrência de domínio declara esse owner como `primary_context`;
- ocorrência cross-context declara um único contexto primário e participantes
  secundários, sem transferir ownership;
- ocorrência puramente transversal declara `primary_context=N/A`,
  `delivery_scope=PLATFORM` e classificação explícita;
- a FOUND-0003 é `cross_context_foundation`, sem contexto primário e sem dados
  de negócio;
- fluxos com três ou mais contextos usam process manager em Processing quando
  aplicável.

## Paths transversais ativos

Os roots desta tabela existem na baseline candidata. Sua inclusão é um mapping
ativo sujeito ao oráculo de resolução de paths da `DDD-15`.

| Path | Classificação | Regra |
|---|---|---|
| `/apps/web/` | composition root/adapters de apresentação | consome contratos; sem regra autoritativa |
| `/apps/api/` | composition root HTTP/SSE | chama casos de uso; sem domínio próprio |
| `/apps/worker-cpu/` | adapter operacional | executa application services/ports |
| `/apps/worker-gpu/` | adapter operacional | traduz runtime de IA via ACL |
| `/platform/contracts-kernel/` | Shared Kernel mínimo | IDs, envelopes e primitives versionados |
| `/platform/geo-primitives/` | primitives estáveis | sem comportamento específico de contexto |
| `/platform/observability/` | capacidade transversal | projeções/telemetria; sem write ownership de negócio |
| `/platform/security/` | capacidade transversal | políticas e controles; não é contexto |
| `/platform/test-harness/` | capacidade transversal | pertence à FOUND-0010, não a esta ocorrência |
| `/infra/` | infraestrutura/adapters | não possui aggregate ou schema de negócio |
| `/05-contracts/` | registry gerado | fonte canônica permanece no producer context |

`/tests/system/` não existe e não integra o registry ativo. O layout normativo
o classifica separadamente como `PLANNED_NOT_CREATED`, sob responsabilidade
futura da FOUND-0009, mas o file plan vigente dessa FOUND não autoriza sua
criação. A FOUND-0010 controla apenas o harness e os testes arquiteturais
explicitamente listados em seu próprio file plan. Portanto, o path não pode
ser interpretado como root existente, skeleton materializado ou autorização de
criação pela FOUND-0003.

Frontend, backend, geospatial, AI/ML, security, privacy, QA e DevOps são
disciplinas. API, workers, filas, GDAL/Rasterio, runtimes de IA, S3/MinIO e
serviços de deploy são superfícies/adapters. Nenhum deles é Bounded Context.

## Shared Kernel

Não existe contexto `Shared`. O Shared Kernel mínimo pode conter apenas IDs
opacos, `EventEnvelope`, tipos estáveis de tempo/erro e primitives
geoespaciais aprovadas (`CRSRef`, `Bounds`, `AffineTransform`). Ele possui:

- owner de path explícito em `PLATFORM`;
- consumidores identificáveis;
- boundary limitada a primitives sem regra de negócio;
- mudança/versionamento governados por contrato e ADR;
- proibição de entities, repositories, policies e services de negócio.

Qualquer ampliação exige ADR; não é autorizada por esta ocorrência.

## Riscos e materialização pendente

| Contexto | Risco de boundary | Ainda não materializado por esta ocorrência |
|---|---|---|
| Identity | authorization projection stale ou escopo tenant perdido | implementação funcional de A0.2 |
| Projects | referência virar ownership implícito de raster/artifact | implementação funcional dos sprints de produto |
| Catalog | Source Catalog e Edit Catalog divergirem em linguagem/cadência | contratos e implementação de A0.3/produto |
| Raster | vazamento de CRS/grid/nodata ou tipos de engine | implementação funcional de A0.3/produto |
| Editing | confundir EditOperation com Processing Operation | implementação funcional dos sprints de produto |
| Segmentation | misturar lifecycle semântico com job/invocação | implementação funcional dos sprints de produto |
| AI | vazar tipos do runtime ou acoplar capability ao nome do modelo | implementação funcional de A0.3/produto |
| Storage | confundir bytes/object ref com significado do output | implementação funcional de A0.2 |
| Processing | crescer além de coordenação e reimplementar invariantes | implementação funcional de A0.2 |
| Analysis | perder alinhamento, unidades ou rastreabilidade analítica | implementação funcional dos sprints de produto |

Também permanecem deferidos:

- enforcement automático de imports/ciclos/boundaries — FOUND-0002;
- skeleton funcional de domain/application — FOUND-0005;
- reorganização de testes por camada/package — FOUND-0009;
- harness arquitetural — FOUND-0010;
- nested `AGENTS.md` e packs por contexto — não autorizados pelo file plan;
- implementação de APIs, schemas físicos, migrations e serviços — issues
  próprias dos respectivos contextos.

## Rollback

Antes da integração, reverter apenas os commits documentais da FOUND-0003.
Após integração, usar branch dedicada e `git revert` revisado. Rollback deve
preservar ADR-041, os dez contextos canônicos, contratos publicados, lineage e
evidência histórica; não pode restaurar a lista superseded de 19 contextos,
criar `Shared` ou converter `PLATFORM` em Bounded Context.
