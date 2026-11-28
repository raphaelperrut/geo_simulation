# Fase F — Revisão do Sprint 1.10: Composição, publicação, preview, histórico e undo/redo

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.6; 1.9`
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
| DATABASE | 3 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 5 | Todas as demais issues registram `N/A` justificado. |
| GEO | 8 | Todas as demais issues registram `N/A` justificado. |
| AI | 0 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-1601 — MaskCompositor](../../../08-delivery/issues/GEO-1601.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-1603 — Publicar overlay tiles](../../../08-delivery/issues/GEO-1603.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/web`; `/apps/web/src/features/processing`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-1604 — Preview antes de aceitar](../../../08-delivery/issues/GEO-1604.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/apps/web`; `/apps/web/src/features/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-1605 — Output image validator](../../../08-delivery/issues/GEO-1605.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-1701 — Pilha de histórico](../../../08-delivery/issues/GEO-1701.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/migrations/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-1702 — Undo](../../../08-delivery/issues/GEO-1702.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/migrations/editing`; `/apps/web`; `/apps/web/src/features/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial; runbook/diagnostic bundle.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-1703 — Redo](../../../08-delivery/issues/GEO-1703.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/apps/web`; `/apps/web/src/features/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-1704 — Histórico visual](../../../08-delivery/issues/GEO-1704.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/migrations/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2201 — Slider antes/depois](../../../08-delivery/issues/GEO-2201.md)

- **Dependências:** nenhuma explícita; gate `1.10<-1.6,1.9`.
- **Arquivos:** `/contexts/editing/domain`; `/contexts/editing/application`; `/contexts/editing/adapters`; `/contexts/editing/contracts-public`; `/contexts/editing/tests`; `/apps/web`; `/apps/web/src/features/editing`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial.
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
