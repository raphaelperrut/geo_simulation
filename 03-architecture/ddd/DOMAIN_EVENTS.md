# Catálogo de eventos de domínio

## Envelope obrigatório

`event_id`, `event_type`, `event_version`, `occurred_at`, `producer_context`, `tenant_id`, `organization_id` quando aplicável, `correlation_id`, `causation_id`, aggregate type/id/version e payload validado. Eventos são fatos no passado, não comandos disfarçados.

| Contexto | Evento | Consumidores principais | Finalidade |
|---|---|---|---|
| Identity | OrganizationCreated.v1 | Projects, Processing | criar projeções/limites iniciais |
| Identity | MembershipGranted.v1 | Projects, audit read model | atualizar autorização projetada |
| Identity | MembershipRevoked.v1 | todos | invalidar acessos futuros |
| Projects | ProjectCreated.v1 | Editing, Analysis | disponibilizar referência de projeto |
| Projects | SceneChanged.v1 | Editing, read models | invalidar projeções dependentes |
| Catalog | SourceRegistered.v1 | Projects, Raster | disponibilizar fonte elegível |
| Catalog | ProviderPolicyChanged.v1 | Processing, Storage | reavaliar operações e retenção futuras |
| Catalog | LicenseAttested.v1 | Processing | liberar capacidade permitida |
| Catalog | TemplateApproved.v1 | Editing, AI | disponibilizar versão imutável |
| Raster | RasterValidated.v1 | Projects, Editing, Analysis | confirmar grid e readiness |
| Raster | PatchPrepared.v1 | Processing | disponibilizar input materializado |
| Raster | OverlayComposed.v1 | Editing, Storage | registrar output raster lógico |
| Editing | EditRequested.v1 | Processing | iniciar saga de edição |
| Editing | EditRevisionCreated.v1 | Projects, read models | atualizar preview/histórico |
| Editing | EditAccepted.v1 | Processing, Storage | permitir publicação/exportação |
| Segmentation | SegmentationRequested.v1 | Processing | iniciar execução semântica |
| Segmentation | SegmentationCompleted.v1 | Editing, Analysis | disponibilizar máscara/resultado |
| Segmentation | VectorizationCompleted.v1 | Projects, Storage | disponibilizar vetor derivado |
| AI | RouteDecided.v1 | Processing | fixar backend/modelo no plano |
| AI | ModelInvocationCompleted.v1 | Processing | normalizar resultado técnico |
| Storage | ArtifactRegistered.v1 | Processing, context owner | confirmar persistência e hash |
| Storage | ArtifactExpired.v1 | owners/read models | sinalizar expiração planejada |
| Processing | WorkflowPlanned.v1 | owners/read models | expor plano materializado |
| Processing | JobProgressed.v1 | UI/read models | progresso sem alterar domínio originador |
| Processing | WorkflowSucceeded.v1 | context owner | permitir criação do resultado de domínio |
| Processing | WorkflowFailed.v1 | context owner, diagnostics | encerrar processo com falha tipada |
| Analysis | AnalysisCompleted.v1 | Projects, Storage | disponibilizar resultado analítico |
| Analysis | AnalysisReportIssued.v1 | Projects, read models | disponibilizar relatório |

## Compatibilidade

Mudança aditiva preserva versão quando consumidores antigos continuam válidos; mudança semântica ou remoção exige nova versão. Producer mantém janela de compatibilidade e fixtures contratuais. Nenhum consumer depende de campo não publicado.
