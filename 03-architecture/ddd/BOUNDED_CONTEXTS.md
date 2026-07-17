# Bounded Contexts canônicos

**Status:** `APPROVED` — ADR-041

| Contexto | Tipo | Aggregates principais | Dados sob ownership | Eventos principais | Responsabilidade |
|---|---|---|---|---|---|
| Identity | generic | Organization; Membership | tenant, organization, membership, role assignment | OrganizationCreated; MembershipGranted; MembershipRevoked; RoleChanged | Autenticar subject externo, manter organizações, memberships e autorização contextual. |
| Projects | supporting | Project; Scene | project, scene, layer reference, reference asset reference | ProjectCreated; SceneCreated; LayerAttached; ReferenceLinked | Organizar o trabalho do usuário sem possuir bytes raster nem histórico de execução. |
| Catalog | supporting | DataSource; ProviderPolicy; LicenseAttestation; EditCase; Template | source descriptor, policy, license attestation, edit case, template | SourceRegistered; SourcePolicyChanged; LicenseAttested; TemplateApproved; EditCasePublished | Catalogar fontes, permissões, casos de edição, templates e regras de elegibilidade. |
| Raster | core | RasterDataset; RasterVersion; TilePyramid | grid specification, raster metadata, patch specification, tile pyramid, composition specification | RasterRegistered; RasterValidated; PatchPrepared; OverlayComposed; TilePyramidBuilt | Preservar semântica geoespacial, grid, patches, COG, tiling e composição raster. |
| Editing | core | EditSession; EditRevision | AOI, mask, guidance, edit operation, revision, acceptance | EditSessionStarted; EditRequested; EditRevisionCreated; EditAccepted; EditReverted | Controlar intenção, máscara, guidance, revisão, preview, aceite e histórico reversível. |
| Segmentation | core | SegmentationRun; ClassificationRun; VectorizationRun | selection request, segmentation mask, class schema, classified raster reference, vector result reference | SegmentationRequested; SegmentationCompleted; ClassificationCorrected; VectorizationCompleted | Selecionar, classificar e vetorizar feições sem alterar diretamente Projects ou Raster. |
| AI | supporting | ModelRegistration; Capability; RoutingPolicy; PromptBundle | backend descriptor, model manifest, capability, route decision, prompt bundle | ModelApproved; CapabilityPublished; RouteDecided; ModelInvocationRequested; ModelInvocationCompleted | Normalizar modelos, capacidades, prompts, roteamento e invocação de backends. |
| Storage | generic | Artifact; ArtifactRelation; RetentionPolicy | object reference, hash, media type, lineage relation, retention state | ArtifactRegistered; ArtifactLinked; ArtifactPublished; ArtifactExpired; ArtifactDeleted | Registrar artefatos imutáveis, hashes, lineage, retenção e referências a objetos. |
| Processing | supporting | WorkflowRun; ExecutionPlan; Operation; Job; ComputeBudget | workflow state, job state, task attempt, reservation, usage ledger, export/publication request | WorkflowPlanned; JobQueued; JobStarted; JobProgressed; JobSucceeded; JobFailed; JobCancelled; ExportCompleted | Orquestrar processos, jobs, retries, quotas, quality gates, exportação e publicação. |
| Analysis | core | AnalysisRun; ChangeAnalysis | analysis definition, band mapping, zonal statistics, measurement, report reference | AnalysisRequested; AnalysisCompleted; ChangeDetected; AnalysisReportIssued | Executar índices, medidas, operações espaciais, comparação e relatórios analíticos. |

## Exclusões explícitas

- `frontend`, `backend`, `geo`, `ai-ml`, `jobs`, `storage engine`, `worker-cpu` e `worker-gpu` não são contextos canônicos;
- observabilidade, segurança, CI/CD, audit read model e API gateway são capacidades de plataforma;
- exportação e publicação são processos coordenados por Processing; Raster define o formato e Storage registra o artefato;
- vetorização pertence a Segmentation por compartilhar linguagem, lifecycle e invariantes da extração semântica;
- quotas de computação pertencem a Processing; Identity apenas identifica a organização beneficiária.

## Invariante global

Todo dado de negócio tem exatamente um contexto owner. Integrações carregam snapshots e IDs; nunca transferem ownership implícito.
