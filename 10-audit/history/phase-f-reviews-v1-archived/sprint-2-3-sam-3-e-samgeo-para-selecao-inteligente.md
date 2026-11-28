# Fase F — Revisão do Sprint 2.3: SAM 3 e SAMGeo para seleção inteligente

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.7; 1.8; A0.3`
- **Issues:** 5
- **Critérios rastreados nas fichas:** 100

## Gate de entrada

- [ ] todos os predecessores estão `PASS` com evidência;
- [ ] dependências explícitas das issues estão `DONE` e integradas;
- [ ] ownership de arquivos foi confirmado e colisões foram resolvidas;
- [ ] contratos, ADRs, dados, licenças, modelos e capacidade foram validados;
- [ ] plano de teste, artefatos, integração e rollback está aprovado;

## Cobertura técnica do sprint

| Superfície | Issues que exigem a superfície | Regra |
|---|---:|---|
| API | 0 | Todas as demais issues registram `N/A` justificado. |
| DATABASE | 0 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 1 | Todas as demais issues registram `N/A` justificado. |
| GEO | 5 | Todas as demais issues registram `N/A` justificado. |
| AI | 4 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-0801 — SegmentationService](../../../08-delivery/issues/GEO-0801.md)

- **Dependências:** nenhuma explícita; gate `2.3<-1.7,1.8,A0.3`.
- **Arquivos:** `/contexts/segmentation/domain`; `/contexts/segmentation/application`; `/contexts/segmentation/adapters`; `/contexts/segmentation/contracts-public`; `/contexts/segmentation/tests`; `/apps/web`; `/apps/web/src/features/segmentation`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-0802 — SAM 3 por ponto/box](../../../08-delivery/issues/GEO-0802.md)

- **Dependências:** nenhuma explícita; gate `2.3<-1.7,1.8,A0.3`.
- **Arquivos:** `/contexts/segmentation/domain`; `/contexts/segmentation/application`; `/contexts/segmentation/adapters`; `/contexts/segmentation/contracts-public`; `/contexts/segmentation/tests`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-0803 — SAM 3 por texto/conceito](../../../08-delivery/issues/GEO-0803.md)

- **Dependências:** nenhuma explícita; gate `2.3<-1.7,1.8,A0.3`.
- **Arquivos:** `/contexts/segmentation/domain`; `/contexts/segmentation/application`; `/contexts/segmentation/adapters`; `/contexts/segmentation/contracts-public`; `/contexts/segmentation/tests`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-0804 — SAM 3 por exemplar](../../../08-delivery/issues/GEO-0804.md)

- **Dependências:** nenhuma explícita; gate `2.3<-1.7,1.8,A0.3`.
- **Arquivos:** `/contexts/segmentation/domain`; `/contexts/segmentation/application`; `/contexts/segmentation/adapters`; `/contexts/segmentation/contracts-public`; `/contexts/segmentation/tests`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-0805 — SAMGeo](../../../08-delivery/issues/GEO-0805.md)

- **Dependências:** nenhuma explícita; gate `2.3<-1.7,1.8,A0.3`.
- **Arquivos:** `/contexts/segmentation/domain`; `/contexts/segmentation/application`; `/contexts/segmentation/adapters`; `/contexts/segmentation/contracts-public`; `/contexts/segmentation/tests`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

## Review de encerramento

- [ ] todas as issues integrais estão `DONE` e responsabilidades parciais foram demonstradas;
- [ ] API, banco, frontend, geo e IA foram reconciliados conforme aplicabilidade;
- [ ] testes e artefatos estão íntegros, reproduzíveis e vinculados a commits;
- [ ] contracts/schemas/migrations/docs/clientes foram sincronizados;
- [ ] rollback e recuperação foram demonstrados;
- [ ] reviewer independente emitiu `APPROVED` sem `BLOCKER` ou `HIGH` aberto;
- [ ] matrizes, status e changelog foram atualizados;

## Parecer da Fase F

O sprint está **documentalmente revisado** sob o padrão da Fase F (`PASS_DOCUMENTAL`), mas não está concluído. O encerramento operacional depende da execução dos gates acima e das evidências de cada issue.
