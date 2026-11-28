# Fase F — Revisão do Sprint A0.1: Fundação modular, boundaries e governança de código

- **Data:** 2026-07-15
- **Resultado documental:** `PASS_DOCUMENTAL`
- **Status de implementação:** `NOT_STARTED` ou conforme ficha individual; nenhuma implementação foi presumida.
- **Predecessores:** `ENTRY`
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
| API | 0 | Todas as demais issues registram `N/A` justificado. |
| DATABASE | 1 | Todas as demais issues registram `N/A` justificado. |
| FRONTEND | 0 | Todas as demais issues registram `N/A` justificado. |
| GEO | 0 | Todas as demais issues registram `N/A` justificado. |
| AI | 0 | Todas as demais issues registram `N/A` justificado. |

## Issues revisadas

### [FOUND-0001 — Materializar o layout normativo do monorepo](../../../08-delivery/issues/FOUND-0001.md)

- **Dependências:** nenhuma explícita; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/03-architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0002 — Configurar regras automáticas de dependência](../../../08-delivery/issues/FOUND-0002.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 14 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0003 — Materializar bounded contexts e owners](../../../08-delivery/issues/FOUND-0003.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0004 — Definir convenções de módulos e limite de tamanho](../../../08-delivery/issues/FOUND-0004.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 14 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0005 — Gerar skeleton de domain e application](../../../08-delivery/issues/FOUND-0005.md)

- **Dependências:** FOUND-0001, FOUND-0003; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0006 — Centralizar contratos compartilhados](../../../08-delivery/issues/FOUND-0006.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0007 — Definir ownership de migrations](../../../08-delivery/issues/FOUND-0007.md)

- **Dependências:** FOUND-0003; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/03-architecture`; `/platform/contracts-kernel`; `/05-contracts`; `/migrations`; `/infra`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `REQUIRED` — Migration owner-scoped, constraints, tenant scope, transação, rollback e compatibilidade expand/contract são obrigatórios.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint; migration expand/contract; persistência/rollback; isolamento de tenant quando aplicável.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff; migration + plano de rollback; evidência de integridade/isolamento.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente + owner de dados/migrations; implementação `NOT_STARTED`.

### [FOUND-0008 — Configurar lint, typecheck e formatting unificados](../../../08-delivery/issues/FOUND-0008.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0009 — Configurar testes por camada e package](../../../08-delivery/issues/FOUND-0009.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/platform/contracts-kernel`; `/05-contracts`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0010 — Criar harness mínimo de arquitetura](../../../08-delivery/issues/FOUND-0010.md)

- **Dependências:** FOUND-0002, FOUND-0009; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/03-architecture`; `/platform/test-harness`; `/06-quality`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0011 — Definir política de branches, worktrees e ownership](../../../08-delivery/issues/FOUND-0011.md)

- **Dependências:** nenhuma explícita; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/03-architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0012 — Criar templates de handoff e rollback fundacional](../../../08-delivery/issues/FOUND-0012.md)

- **Dependências:** nenhuma explícita; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0013 — Atualizar AGENTS e context packs para A0](../../../08-delivery/issues/FOUND-0013.md)

- **Dependências:** FOUND-0001; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`.
- **API:** `N/A` — Nenhuma alteração de API pública é autorizada por esta issue.
- **Banco:** `N/A` — Nenhuma alteração persistente de schema ou migration é autorizada por esta issue.
- **Frontend:** `N/A` — Nenhuma entrega de interface é exigida; eventual UI depende de issue própria.
- **Geo:** `N/A` — Nenhuma transformação ou produto geoespacial é produzido por esta issue.
- **IA:** `N/A` — Nenhum modelo, inferência ou roteamento de IA é autorizado por esta issue.
- **Testes:** unitários do owner; aceite por critério; regressão do sprint.
- **Artefatos:** REPORT: relatório de testes; AUDIT: registro de review; evidence bundle do handoff.
- **Critérios:** 12 checkboxes existentes, todos com oráculo/evidência obrigatórios.
- **Review:** `PASS_DOCUMENTAL`; reviewers: Tech Lead + QA independente; implementação `NOT_STARTED`.

### [FOUND-0014 — Executar review independente da fundação modular](../../../08-delivery/issues/FOUND-0014.md)

- **Dependências:** FOUND-0001, FOUND-0002, FOUND-0003, FOUND-0010; gate `A0.1<-ENTRY`.
- **Arquivos:** `/platform/architecture`; `/platform/test-harness`; `/06-quality`.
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
