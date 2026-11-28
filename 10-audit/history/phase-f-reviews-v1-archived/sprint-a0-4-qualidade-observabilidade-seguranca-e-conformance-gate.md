# Fase F — Revisão do Sprint A0.4: Qualidade, observabilidade, segurança e conformance gate

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `A0.2; A0.3`
- **Issues:** 14
- **Critérios rastreados nas fichas:** 172

## Gate de entrada

- [ ] todos os predecessores estão `PASS` com evidência;
- [ ] dependências explícitas das issues estão `DONE` e integradas;
- [ ] ownership de arquivos foi confirmado e colisões foram resolvidas;
- [ ] contratos, ADRs, dados, licenças, modelos e capacidade foram validados;
- [ ] plano de teste, artefatos, integração e rollback está aprovado;

## Cobertura técnica do sprint

| Superfície | Issues que exigem a superfície | Regra |
|---|---:|---|
| API | 2 | Todas as demais issues registram `N/A` justificado. |
| DATABASE | 4 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 1 | Todas as demais issues registram `N/A` justificado. |
| GEO | 0 | Todas as demais issues registram `N/A` justificado. |
| AI | 0 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [FOUND-0043 — Materializar Quality Gate Contract](../../../08-delivery/issues/FOUND-0043.md)

- **Dependências:** FOUND-0040; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; runbook/diagnostic bundle.
- **Critérios:** 14 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0044 — Definir taxonomia de erros](../../../08-delivery/issues/FOUND-0044.md)

- **Dependências:** FOUND-0006; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; runbook/diagnostic bundle.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0045 — Definir pacote de diagnóstico por job](../../../08-delivery/issues/FOUND-0045.md)

- **Dependências:** FOUND-0020, FOUND-0044; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/migrations/processing`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; runbook/diagnostic bundle.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [FOUND-0046 — Definir convenções de logs estruturados](../../../08-delivery/issues/FOUND-0046.md)

- **Dependências:** FOUND-0026; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; runbook/diagnostic bundle.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0047 — Definir métricas e traces ponta a ponta](../../../08-delivery/issues/FOUND-0047.md)

- **Dependências:** FOUND-0046; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/migrations/processing`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; policy/authz; segredos e dados sensíveis; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; runbook/diagnostic bundle.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + Security/Legal + owner de dados/migrations; implementação `NOT_STARTED`.

### [FOUND-0048 — Definir baseline de segurança e segredos](../../../08-delivery/issues/FOUND-0048.md)

- **Dependências:** FOUND-0001; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/observability`; `/platform/security`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; policy/authz; segredos e dados sensíveis.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + Security/Legal; implementação `NOT_STARTED`.

### [FOUND-0049 — Definir supply-chain gates e SBOM](../../../08-delivery/issues/FOUND-0049.md)

- **Dependências:** FOUND-0048; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/observability`; `/platform/security`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; policy/authz; segredos e dados sensíveis.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + Security/Legal; implementação `NOT_STARTED`.

### [FOUND-0050 — Definir backup, restore e consistência](../../../08-delivery/issues/FOUND-0050.md)

- **Dependências:** FOUND-0015, FOUND-0025; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/contexts/storage/domain`; `/contexts/storage/application`; `/contexts/storage/adapters`; `/contexts/storage/contracts-public`; `/contexts/storage/tests`; `/migrations/storage`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; failure injection; observabilidade; restore/rollback operacional.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; runbook/diagnostic bundle.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [FOUND-0051 — Definir API-first e geração de clientes](../../../08-delivery/issues/FOUND-0051.md)

- **Dependências:** FOUND-0006; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/apps/api`; `/platform/contracts-kernel`; `/migrations`; `/infra`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [FOUND-0052 — Definir fronteira do cliente GIS opcional](../../../08-delivery/issues/FOUND-0052.md)

- **Dependências:** FOUND-0051; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/apps/api`; `/platform/contracts-kernel`; `/apps/web`; `/apps/web/src/features/platform`.
- **API:** `REQUIRED` — Contrato/adapter versionado; autenticação/autorização, erros, idempotência e compatibilidade devem ser testados.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; contract/OpenAPI; integração HTTP; autorização negativa; componente; E2E; acessibilidade e estados de erro.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; diff OpenAPI/contrato público; capturas/fluxo E2E; relatório de acessibilidade.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0053 — Criar matriz ADR–contrato–sprint–issue](../../../08-delivery/issues/FOUND-0053.md)

- **Dependências:** nenhuma explícita; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/test-harness`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/platform/contracts-kernel`; `/05-contracts`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0054 — Criar doctor documental da arquitetura](../../../08-delivery/issues/FOUND-0054.md)

- **Dependências:** FOUND-0053; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/test-harness`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/03-architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 14 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0055 — Executar Architecture Conformance Review](../../../08-delivery/issues/FOUND-0055.md)

- **Dependências:** FOUND-0043, FOUND-0047, FOUND-0049, FOUND-0054; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/test-harness`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`; `/06-quality`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0056 — Emitir gate A0 Ready for Implementation Planning](../../../08-delivery/issues/FOUND-0056.md)

- **Dependências:** FOUND-0055; gate `A0.4<-A0.2,A0.3`.
- **Arquivos:** `/platform/architecture`; `/platform/test-harness`; `/contexts/identity/tests`; `/contexts/projects/tests`; `/contexts/catalog/tests`; `/contexts/raster/tests`; `/contexts/editing/tests`; `/contexts/segmentation/tests`; `/contexts/ai/tests`; `/contexts/storage/tests`; `/contexts/processing/tests`; `/contexts/analysis/tests`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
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

O sprint está **documentalmente revisado** sob o padrão da Fase F (`PASS_DOCUMENTAL`), mas não está concluído. O encerramento operacional depende da execução dos gates acima e das evidências de cada issue.
