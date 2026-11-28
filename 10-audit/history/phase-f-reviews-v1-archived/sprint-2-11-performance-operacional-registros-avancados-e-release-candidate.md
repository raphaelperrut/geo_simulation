# Fase F — Revisão do Sprint 2.11: Performance operacional, registros avançados e Release Candidate

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `2.3; 2.4; 2.5; 2.7; 2.8; 2.9; 2.10`
- **Issues:** 11
- **Critérios rastreados nas fichas:** 220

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
| DATABASE | 4 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 5 | Todas as demais issues registram `N/A` justificado. |
| GEO | 7 | Todas as demais issues registram `N/A` justificado. |
| AI | 3 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-2902 — Otimizar overlay tiling](../../../08-delivery/issues/GEO-2902.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10;3.4<-2.11`.
- **Arquivos:** `/contexts/raster/domain`; `/contexts/raster/application`; `/contexts/raster/adapters`; `/contexts/raster/contracts-public`; `/contexts/raster/tests`; `/apps/web`; `/apps/web/src/features/raster`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-2903 — Otimizar fila GPU](../../../08-delivery/issues/GEO-2903.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10;3.4<-2.11`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor; implementação `NOT_STARTED`.

### [GEO-2905 — Registro local de arquivo grande](../../../08-delivery/issues/GEO-2905.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10;3.4<-2.11`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2906 — Registro operacional WMS/XYZ](../../../08-delivery/issues/GEO-2906.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10;3.4<-2.11`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/apps/web`; `/apps/web/src/features/catalog`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2907 — Tiling com overlap e mosaicagem](../../../08-delivery/issues/GEO-2907.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10;3.4<-2.11`.
- **Arquivos:** `/contexts/raster/domain`; `/contexts/raster/application`; `/contexts/raster/adapters`; `/contexts/raster/contracts-public`; `/contexts/raster/tests`; `/platform/geo-primitives`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-3201 — E2E sobre mosaico local](../../../08-delivery/issues/GEO-3201.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
- **Arquivos:** `/contexts/raster/domain`; `/contexts/raster/application`; `/contexts/raster/adapters`; `/contexts/raster/contracts-public`; `/contexts/raster/tests`; `/apps/web`; `/apps/web/src/features/raster`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-3202 — E2E sobre WMS/WMTS/XYZ custom](../../../08-delivery/issues/GEO-3202.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/apps/web`; `/apps/web/src/features/catalog`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial; runbook/diagnostic bundle.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-3203 — E2E sobre Google Satellite](../../../08-delivery/issues/GEO-3203.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/apps/web`; `/apps/web/src/features/catalog`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; Model Manifest; Router Audit; estimativa e medição de recursos; runbook/diagnostic bundle.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-3204 — E2E múltiplos backends](../../../08-delivery/issues/GEO-3204.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
- **Arquivos:** `/contexts/ai/domain`; `/contexts/ai/application`; `/contexts/ai/adapters`; `/contexts/ai/contracts-public`; `/contexts/ai/tests`; `/apps/worker-gpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor; implementação `NOT_STARTED`.

### [GEO-3205 — E2E análise](../../../08-delivery/issues/GEO-3205.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
- **Arquivos:** `/contexts/analysis/domain`; `/contexts/analysis/application`; `/contexts/analysis/adapters`; `/contexts/analysis/contracts-public`; `/contexts/analysis/tests`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-3206 — E2E exportação e auditoria](../../../08-delivery/issues/GEO-3206.md)

- **Dependências:** nenhuma explícita; gate `2.11<-2.3,2.4,2.5,2.7,2.8,2.9,2.10`.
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
