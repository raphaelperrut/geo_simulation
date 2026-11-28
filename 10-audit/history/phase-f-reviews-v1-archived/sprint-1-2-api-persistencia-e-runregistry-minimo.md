# Fase F — Revisão do Sprint 1.2: API, persistência e RunRegistry mínimo

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.1`
- **Issues:** 7
- **Critérios rastreados nas fichas:** 141

## Gate de entrada

- [ ] todos os predecessores estão `PASS` com evidência;
- [ ] dependências explícitas das issues estão `DONE` e integradas;
- [ ] ownership de arquivos foi confirmado e colisões foram resolvidas;
- [ ] contratos, ADRs, dados, licenças, modelos e capacidade foram validados;
- [ ] plano de teste, artefatos, integração e rollback está aprovado;

## Cobertura técnica do sprint

| Superfície | Issues que exigem a superfície | Regra |
|---|---:|---|
| API | 5 | Todas as demais issues registram `N/A` justificado. |
| DATABASE | 5 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 1 | Todas as demais issues registram `N/A` justificado. |
| GEO | 1 | Todas as demais issues registram `N/A` justificado. |
| AI | 0 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-0201 — Configurar FastAPI](../../../08-delivery/issues/GEO-0201.md)

- **Dependências:** nenhuma explícita; gate `0.1<-A0.4;0.2<-0.1;1.2<-1.1`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/platform/contracts-kernel`; `/migrations`; `/infra`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0202 — Configurar PostgreSQL + PostGIS](../../../08-delivery/issues/GEO-0202.md)

- **Dependências:** nenhuma explícita; gate `0.1<-A0.4;0.2<-0.1;1.2<-1.1`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/migrations`; `/infra`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0203 — Implementar repositórios](../../../08-delivery/issues/GEO-0203.md)

- **Dependências:** nenhuma explícita; gate `1.2<-1.1`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/migrations`; `/infra`; `/apps/web/src/features/platform`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0204 — Endpoints de projeto](../../../08-delivery/issues/GEO-0204.md)

- **Dependências:** nenhuma explícita; gate `1.2<-1.1`.
- **Arquivos:** `/contexts/projects/domain`; `/contexts/projects/application`; `/contexts/projects/adapters`; `/contexts/projects/contracts-public`; `/contexts/projects/tests`; `/apps/api`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-0205 — Endpoints de fonte de dados](../../../08-delivery/issues/GEO-0205.md)

- **Dependências:** nenhuma explícita; gate `1.2<-1.1`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/apps/api`; `/migrations/catalog`; `/platform/geo-primitives`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0206 — RunRegistry e estrutura de artefatos](../../../08-delivery/issues/GEO-0206.md)

- **Dependências:** nenhuma explícita; gate `1.2<-1.1`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/api`; `/migrations/processing`; `/apps/worker-cpu`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0207 — Contratos HTTP mínimos](../../../08-delivery/issues/GEO-0207.md)

- **Dependências:** nenhuma explícita; gate `1.2<-1.1`.
- **Arquivos:** `/platform/architecture`; `/apps/web`; `/apps/api`; `/platform/contracts-kernel`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público.
- **Critérios:** 21 checkboxes existentes, todos com oráculo/evidência obrigatórios.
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
