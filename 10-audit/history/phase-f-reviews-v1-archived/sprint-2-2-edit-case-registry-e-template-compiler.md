# Fase F — Revisão do Sprint 2.2: Edit Case Registry e Template Compiler

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.12; A0.3`
- **Issues:** 12
- **Critérios rastreados nas fichas:** 251

## Gate de entrada

- [ ] todos os predecessores estão `PASS` com evidência;
- [ ] dependências explícitas das issues estão `DONE` e integradas;
- [ ] ownership de arquivos foi confirmado e colisões foram resolvidas;
- [ ] contratos, ADRs, dados, licenças, modelos e capacidade foram validados;
- [ ] plano de teste, artefatos, integração e rollback está aprovado;

## Cobertura técnica do sprint

| Superfície | Issues que exigem a superfície | Regra |
|---|---:|---|
| API | 1 | Todas as demais issues registram `N/A` justificado. |
| DATABASE | 10 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 3 | Todas as demais issues registram `N/A` justificado. |
| GEO | 3 | Todas as demais issues registram `N/A` justificado. |
| AI | 5 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-0106 — Modelar EditCaseTemplate e CaseRegistry](../../../08-delivery/issues/GEO-0106.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 21 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0107 — Contrato PromptBundle](../../../08-delivery/issues/GEO-0107.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/ai/domain`; `/contexts/ai/application`; `/contexts/ai/adapters`; `/contexts/ai/contracts-public`; `/contexts/ai/tests`; `/apps/worker-gpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor; implementação `NOT_STARTED`.

### [GEO-0208 — Persistência do Edit Case Registry](../../../08-delivery/issues/GEO-0208.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 22 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0209 — Endpoint de compilação de template](../../../08-delivery/issues/GEO-0209.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/apps/api`; `/migrations/catalog`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; policy/authz; segredos e dados sensíveis.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + Security/Legal + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-1005 — Roteamento com hints de template](../../../08-delivery/issues/GEO-1005.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/ai/domain`; `/contexts/ai/application`; `/contexts/ai/adapters`; `/contexts/ai/contracts-public`; `/contexts/ai/tests`; `/apps/web`; `/apps/web/src/features/ai`; `/platform/geo-primitives`; `/apps/worker-gpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor; implementação `NOT_STARTED`.

### [GEO-1006 — Roteamento dirigido por template](../../../08-delivery/issues/GEO-1006.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/ai/domain`; `/contexts/ai/application`; `/contexts/ai/adapters`; `/contexts/ai/contracts-public`; `/contexts/ai/tests`; `/migrations/ai`; `/apps/web`; `/apps/web/src/features/ai`; `/apps/worker-gpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 21 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-1607 — Quality gates por template](../../../08-delivery/issues/GEO-1607.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/platform/geo-primitives`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial.
- **Critérios:** 21 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2406 — Biblioteca de prompts](../../../08-delivery/issues/GEO-2406.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3;2.9<-1.12,2.2`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2409 — Wizard de criação de caso de uso](../../../08-delivery/issues/GEO-2409.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/apps/web`; `/apps/web/src/features/catalog`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 25 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2410 — Galeria de casos de uso](../../../08-delivery/issues/GEO-2410.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2707 — Harness por template de caso de uso](../../../08-delivery/issues/GEO-2707.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 21 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-2805 — Governança de templates sensíveis](../../../08-delivery/issues/GEO-2805.md)

- **Dependências:** nenhuma explícita; gate `2.2<-1.12,A0.3`.
- **Arquivos:** `/contexts/catalog/domain`; `/contexts/catalog/application`; `/contexts/catalog/adapters`; `/contexts/catalog/contracts-public`; `/contexts/catalog/tests`; `/migrations/catalog`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; policy/authz; segredos e dados sensíveis.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS_SOURCE_RESOLVED`; reviewers: Tech Lead + QA independente + Security/Legal + owner de dados/migrations; implementação `NOT_STARTED`.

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
