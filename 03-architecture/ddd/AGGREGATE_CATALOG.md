# Catálogo de aggregates e invariantes

## Identity

- **Organization:** tenant imutável; ao menos um owner ativo; membership não atravessa tenant.
- **Membership:** subject único por organização; role assignment validado server-side; revogação invalida autorização futura.

## Projects

- **Project:** pertence a uma organização; referências de scene/layer não transferem ownership dos dados referenciados.
- **Scene:** base layer e overlays têm papéis distintos; base não é sobrescrita por edição; ordem de camadas é consistente.

## Catalog

- **DataSource:** tipo, endpoint/URI, policy e versão são explícitos; fonte proibida não pode ser promovida por UI.
- **ProviderPolicy:** decisões de view/capture/process/retain/export são independentes e versionadas.
- **LicenseAttestation:** subject, organização, fonte, versão, timestamp e termos aceitos são imutáveis.
- **EditCase/Template:** versão aprovada é imutável; lifecycle segue DRAFT→REVIEW→APPROVED→DEPRECATED→RETIRED.

## Raster

- **RasterDataset/RasterVersion:** GridSpec completo; versão publicada é imutável; patch preserva transform e lineage.
- **TilePyramid:** z/x/y, extent, CRS e resampling são determinísticos; overlay mantém alpha/nodata.

## Editing

- **EditSession:** referencia Project/Scene por ID; AOI/mask/guidance pertencem à sessão; base nunca é modificada.
- **EditRevision:** cadeia acíclica; uma revisão aceita é explícita; undo/redo movem ponteiro lógico e não apagam histórico.

## Segmentation

- **SegmentationRun:** input e método são imutáveis após dispatch; resultado registra class schema e confidence quando disponível.
- **ClassificationRun/VectorizationRun:** correção cria nova versão; vetores mantêm referência ao raster/classificação de origem.

## AI

- **ModelRegistration:** checkpoint, hash, licença e manifest são imutáveis.
- **Capability:** ID estável; requisitos de input e maturidade versionados.
- **RoutingPolicy:** decisão é determinística para o mesmo snapshot de inputs/policies.
- **PromptBundle:** original, compilado, template, referências, máscara/guidance e hashes formam snapshot imutável.

## Storage

- **Artifact:** hash, object ref, owner e media type são imutáveis; relation graph é acíclico nos vínculos `derived_from`.
- **RetentionPolicy:** deleção só ocorre após expiração, ausência de hold e inexistência de referência protegida.

## Processing

- **WorkflowRun:** idempotency key não gera duas execuções materiais equivalentes.
- **ExecutionPlan:** versão imutável; replanejamento cria nova versão.
- **Job:** estado segue máquina aprovada; retry cria TaskAttempt; cancelamento é cooperativo.
- **ComputeBudget:** reserva precede consumo; ledger é append-only; uso não pode exceder limite sem política explícita.

## Analysis

- **AnalysisRun:** bandas/CRS/unidades e método são explícitos; índices reais exigem bandas compatíveis; aproximações RGB são rotuladas.
- **ChangeAnalysis:** inputs comparados são versionados e alinhados; relatório referencia evidências imutáveis.
