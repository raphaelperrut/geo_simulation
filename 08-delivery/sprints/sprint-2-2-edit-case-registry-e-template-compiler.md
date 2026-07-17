# Sprint 2.2 — Edit Case Registry e Template Compiler

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Emenda normativa — Fase A revalidada

> Sprint bloqueado até Prompt Bundle Specification, Edit Case Registry Specification, Template Lifecycle Specification, Template Slot Type System, Template Compatibility Policy, Sensitive Template Governance e respectivos JSON Schemas estarem aprovados.

## Resultado do sprint

Sistema extensível por casos de uso, com governança, versionamento e testes.

## Contexto de produto

### Persona

Product owner / administrador de templates

### História de usuário

Como administrador de produto, quero cadastrar casos de uso versionados para que o SaaS gere prompts, rotas de IA, validações e outputs sem quebrar casos anter…

### Contexto

Prompts soltos não escalam. O roadmap passa a tratar casos de edição como especificações versionadas, auditáveis e testáveis.

### Caso de uso

Admin cria template “substituir vegetação por área pavimentada”, define slots, prompt interno, negative prompt, engine, quality gates e publica como experiment…

## Escopo de execução

Implementar entidades, persistência, APIs, compilador de PromptBundle, UI de wizard, galeria de casos, harness por template e governança de templates sensíveis.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0106](../issues/GEO-0106.md) | INTEGRAL | Modelar EditCaseTemplate e CaseRegistry | entidades `EditCaseTemplate`, `TemplateSlot`, `TemplatePolicy`, `CaseValidationProfile` e `CaseOutputProfile`; versionamento sem sobrescrev… |
| [GEO-0107](../issues/GEO-0107.md) | INTEGRAL | Contrato PromptBundle | contrato padronizado com `user_prompt`, `internal_prompt`, `negative_prompt`, `router_hints`, `postprocess_hints`, `quality_checks`, `audit… |
| [GEO-0208](../issues/GEO-0208.md) | INTEGRAL | Persistência do Edit Case Registry | migrations para famílias, templates, slots, políticas, variantes, profiles e release approvals; endpoints CRUD internos; auditoria de publi… |
| [GEO-0209](../issues/GEO-0209.md) | INTEGRAL | Endpoint de compilação de template | `POST /templates/{template_id}/compile` valida slots, fonte, licença, política de sensibilidade e retorna PromptBundle sem executar IA. |
| [GEO-1005](../issues/GEO-1005.md) | INTEGRAL | Roteamento com hints de template | templates podem sugerir engine, pós-processamento, validação e vetorização sem acoplar a UI ao backend. |
| [GEO-1006](../issues/GEO-1006.md) | INTEGRAL | Roteamento dirigido por template | `TemplateRouterHints` influenciam engine, fallback, pré-processamento, pós-processamento e checks sem acoplar UI ao backend; decisão regist… |
| [GEO-1607](../issues/GEO-1607.md) | INTEGRAL | Quality gates por template | cada template define limites de outside-mask, alpha leakage, preservação de entorno, contaminação de guidance e objetos proibidos; output r… |
| [GEO-2406](../issues/GEO-2406.md) | INTEGRAL | Biblioteca de prompts | busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto. |
| [GEO-2409](../issues/GEO-2409.md) | INTEGRAL | Wizard de criação de caso de uso | formulário web para cadastrar caso; gera preview do prompt; mostra slots editáveis; valida riscos; salva template experimental; permite dup… |
| [GEO-2410](../issues/GEO-2410.md) | INTEGRAL | Galeria de casos de uso | usuário escolhe caso por categoria, vê descrição, exemplos, campos obrigatórios, status experimental/restrito e outputs esperados. |
| [GEO-2707](../issues/GEO-2707.md) | INTEGRAL | Harness por template de caso de uso | cada template publicado possui fixture, prompt, máscara, métricas automáticas e baseline; release falha se template estável regredir. |
| [GEO-2805](../issues/GEO-2805.md) | INTEGRAL | Governança de templates sensíveis | templates sensíveis exigem rótulo sintético, revisão humana configurável, política de uso permitido/bloqueado, bloqueio de export sem metad… |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Catalog`
- **Bounded Contexts envolvidos:** `Catalog`, `AI`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0106;GEO-0107;GEO-0208;GEO-0209;GEO-1005;GEO-1006;GEO-1607;GEO-2406;GEO-2409;GEO-2410;GEO-2707;GEO-2805

| Partição | Issues |
|---|---:|
| AI | 3 |
| Catalog | 9 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/catalog`, `/contexts/ai`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

FastAPI, Pydantic, PostgreSQL, React, JSON Schema, pytest, harness interno.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Product engineering, template systems, prompt orchestration, governança, backend/frontend integration.

## Validação obrigatória

```bash
make lint && make test && make doctor
```

## Regra de passagem

testar, documentar, commitar e garantir rollback antes do próximo sprint.

## Instruções ao Tech Lead

Antes de abrir tarefas de implementação:

- [ ] confirmar o escopo literal de cada issue e sua cobertura integral/parcial;
- [ ] identificar dependências reais no código e nos contratos, sem inferir requisitos novos;
- [ ] atribuir ownership de arquivos para evitar conflitos entre agentes;
- [ ] definir testes e evidências para cada critério de aceite;
- [ ] registrar qualquer ambiguidade ou truncamento material como blocker de refinamento;
- [ ] planejar rollback e integração antes de iniciar execução paralela;
- [ ] não declarar o sprint concluído enquanto todas as issues e critérios aplicáveis não estiverem demonstrados.

## Emenda normativa — Fase B Requirements Review

- GEO-2406 aqui é backend/registry; UX da biblioteca pertence a 2.9.

## Checklist de encerramento

- [ ] todas as issues do sprint possuem evidência verificável;
- [ ] critérios de aceite atendidos;
- [ ] lint, typecheck, testes e `doctor` aprovados;
- [ ] documentação e contratos afetados atualizados;
- [ ] artefatos, logs e metadados rastreáveis;
- [ ] revisão independente concluída;
- [ ] rollback demonstrado ou documentado;
- [ ] status do sprint atualizado somente após integração.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 2.2 — Edit Case Registry e Template Compiler

*Feito:* Não feito  

*Issues relacionadas:* GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805  

*Persona:* Product owner / administrador de templates  

*História de usuário:* Como administrador de produto, quero cadastrar casos de uso versionados para que o SaaS gere prompts, rotas de IA, validações e outputs sem quebrar casos anter…  

*Contexto:* Prompts soltos não escalam. O roadmap passa a tratar casos de edição como especificações versionadas, auditáveis e testáveis.  

*Caso de uso:* Admin cria template “substituir vegetação por área pavimentada”, define slots, prompt interno, negative prompt, engine, quality gates e publica como experiment…  

*Tarefa:* Implementar entidades, persistência, APIs, compilador de PromptBundle, UI de wizard, galeria de casos, harness por template e governança de templates sensíveis.  


*Issues detalhadas:*


- **GEO-0106 — Modelar EditCaseTemplate e CaseRegistry:** entidades `EditCaseTemplate`, `TemplateSlot`, `TemplatePolicy`, `CaseValidationProfile` e `CaseOutputProfile`; versionamento sem sobrescrev…

- **GEO-0107 — Contrato PromptBundle:** contrato padronizado com `user_prompt`, `internal_prompt`, `negative_prompt`, `router_hints`, `postprocess_hints`, `quality_checks`, `audit…

- **GEO-0208 — Persistência do Edit Case Registry:** migrations para famílias, templates, slots, políticas, variantes, profiles e release approvals; endpoints CRUD internos; auditoria de publi…

- **GEO-0209 — Endpoint de compilação de template:** `POST /templates/{template_id}/compile` valida slots, fonte, licença, política de sensibilidade e retorna PromptBundle sem executar IA.

- **GEO-1005 — Roteamento com hints de template:** templates podem sugerir engine, pós-processamento, validação e vetorização sem acoplar a UI ao backend.

- **GEO-1006 — Roteamento dirigido por template:** `TemplateRouterHints` influenciam engine, fallback, pré-processamento, pós-processamento e checks sem acoplar UI ao backend; decisão regist…

- **GEO-1607 — Quality gates por template:** cada template define limites de outside-mask, alpha leakage, preservação de entorno, contaminação de guidance e objetos proibidos; output r…

- **GEO-2406 — Biblioteca de prompts:** busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto.

- **GEO-2409 — Wizard de criação de caso de uso:** formulário web para cadastrar caso; gera preview do prompt; mostra slots editáveis; valida riscos; salva template experimental; permite dup…

- **GEO-2410 — Galeria de casos de uso:** usuário escolhe caso por categoria, vê descrição, exemplos, campos obrigatórios, status experimental/restrito e outputs esperados.

- **GEO-2707 — Harness por template de caso de uso:** cada template publicado possui fixture, prompt, máscara, métricas automáticas e baseline; release falha se template estável regredir.

- **GEO-2805 — Governança de templates sensíveis:** templates sensíveis exigem rótulo sintético, revisão humana configurável, política de uso permitido/bloqueado, bloqueio de export sem metad…


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Sistema extensível por casos de uso, com governança, versionamento e testes.  

*Skills:* Product engineering, template systems, prompt orchestration, governança, backend/frontend integration.  

*Tecnologias:* FastAPI, Pydantic, PostgreSQL, React, JSON Schema, pytest, harness interno.  

*Arquivos/destinos:* `/packages/domain/edit_cases`, `/apps/api/routes/edit_cases.py`, `/apps/web/src/features/edit-cases`, `/docs/templates`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-2-edit-case-registry-e-template-compiler.md`](../../10-audit/phase-f-reviews/sprint-2-2-edit-case-registry-e-template-compiler.md)
- **Ocorrências revisadas:** `12`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
