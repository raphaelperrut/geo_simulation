# Fase F — Revisão do Sprint 1.8: Jobs assíncronos e orquestração básica

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `1.2; A0.2`
- **Issues:** 4
- **Critérios rastreados nas fichas:** 80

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
| DATABASE | 2 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 2 | Todas as demais issues registram `N/A` justificado. |
| GEO | 1 | Todas as demais issues registram `N/A` justificado. |
| AI | 1 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [GEO-0901 — Configurar Redis + worker](../../../08-delivery/issues/GEO-0901.md)

- **Dependências:** nenhuma explícita; gate `1.8<-1.2,A0.2`.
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

### [GEO-0902 — Lifecycle de EditJob](../../../08-delivery/issues/GEO-0902.md)

- **Dependências:** nenhuma explícita; gate `1.8<-1.2,A0.2`.
- **Arquivos:** `/contexts/processing/domain`; `/contexts/processing/application`; `/contexts/processing/adapters`; `/contexts/processing/contracts-public`; `/contexts/processing/tests`; `/apps/worker-cpu`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL_WITH_AMENDMENTS`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [GEO-0903 — Persistir artefatos de job](../../../08-delivery/issues/GEO-0903.md)

- **Dependências:** nenhuma explícita; gate `1.8<-1.2,A0.2`.
- **Arquivos:** `/contexts/storage/domain`; `/contexts/storage/application`; `/contexts/storage/adapters`; `/contexts/storage/contracts-public`; `/contexts/storage/tests`; `/migrations/storage`; `/apps/web`; `/apps/web/src/features/storage`; `/platform/geo-primitives`; `/apps/worker-gpu`; `/contexts/ai/contracts-public`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `REQUIRED` — Implementar somente no adapter web; estados loading/empty/error, acessibilidade e contrato gerado devem ser demonstrados.
- **Geo:** `REQUIRED` — Preservar CRS, grid, transform, bounds, resolução, NoData, alinhamento e provenance conforme contratos geoespaciais.
- **IA:** `REQUIRED` — Usar AIBackend e Capability Registry; registrar backend efetivo, versão, parâmetros, recursos, validação e publicação.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável; componente; E2E; acessibilidade e estados de erro; fixtures geoespaciais; CRS/grade/alinhamento; NoData/borda/precisão; conformance AIBackend; determinismo/reprodutibilidade; fallback e erro de capacidade; benchmark de recurso/qualidade.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento; capturas/fluxo E2E; relatório de acessibilidade; fixture raster/vetorial; relatório de referência geoespacial; Model Manifest; Router Audit; estimativa e medição de recursos.
- **Critérios:** 20 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + revisor AI/ML não autor + revisor geoespacial não autor + owner de dados/migrations; implementação `NOT_STARTED`.

### [GEO-0904 — Progresso em tempo real](../../../08-delivery/issues/GEO-0904.md)

- **Dependências:** nenhuma explícita; gate `1.8<-1.2,A0.2`.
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
