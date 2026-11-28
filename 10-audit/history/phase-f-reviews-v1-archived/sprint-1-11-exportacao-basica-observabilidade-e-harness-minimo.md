# Fase F — Revisão do Sprint 1.11: Exportação básica, observabilidade e harness mínimo

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.4; 1.10`
- **Issues:** 9
- **Critérios rastreados nas fichas:** 180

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
| FRONTEND | 0 | Todas as demais issues registram `N/A` justificado. |
| GEO | 3 | Todas as demais issues registram `N/A` justificado. |
| AI | 2 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-2301 — Export PNG composto](../../../08-delivery/issues/GEO-2301.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-2302 — Export GeoTIFF composto](../../../08-delivery/issues/GEO-2302.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/platform/geo-primitives`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-2304 — Pacote de auditoria](../../../08-delivery/issues/GEO-2304.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10;2.8<-1.11,2.7`.
- **Arquivos:** `/contexts/storage/domain`; `/contexts/storage/application`; `/contexts/storage/adapters`; `/contexts/storage/contracts-public`; `/contexts/storage/tests`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-2601 — Logs estruturados](../../../08-delivery/issues/GEO-2601.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; runbook/diagnostic bundle.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-2606 — Taxonomia de erros](../../../08-delivery/issues/GEO-2606.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; runbook/diagnostic bundle.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-2701 — Dataset de regressão](../../../08-delivery/issues/GEO-2701.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-2702 — Runner de benchmark](../../../08-delivery/issues/GEO-2702.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor; implementação `NOT_STARTED`.

### [GEO-2703 — Scorecard](../../../08-delivery/issues/GEO-2703.md)

- **Dependências:** nenhuma explícita; gate `1.11<-1.4,1.10`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/platform/test-harness`; `/06-quality`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-2705 — Harness de captura/exportação](../../../08-delivery/issues/GEO-2705.md)

- **Dependências:** nenhuma explícita; gate `0.2<-0.1;1.11<-1.4,1.10`.
- **Arquivos:** `/contexts/raster/domain`; `/contexts/raster/application`; `/contexts/raster/adapters`; `/contexts/raster/contracts-public`; `/contexts/raster/tests`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

## Review de encerramento

- [ ] todas as issues integrais estão `DONE` e responsabilidades parciais foram demonstradas;
- [ ] API, banco, frontend, geo e IA foram reconciliados conforme aplicabilidade;
- [ ] testes e artefatos estão íntegros, reproduzíveis e vinculados a commits;
- [ ] contracts/schemas/migrations/docs/clientes foram sincronizados;
- [ ] rollback e recuperação foram demonstrados;
- [ ] reviewer independente emitiu `APPROVED` sem `BLOCKER` ou `HIGH` aberto;
- [ ] matrizes, status e changelog foram atualizados;

## Parecer da Fase F

O sprint está **documentalmente revisado** sob o padrão da Fase F (`PASS_DOCUMENTAL_WITH_AMENDMENTS`), mas não está concluído. O encerramento operacional depende da execução dos gates acima e das evidências de cada issue.
