# Sprint 2.9 — UX SaaS completa, multi-tenant e quotas

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2401, GEO-2402, GEO-2403, GEO-2404, GEO-2405, GEO-2406, GEO-2407, GEO-2408, GEO-2502, GEO-2503
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Emenda normativa — Fase A revalidada

> Este sprint implementa UI administrativa, onboarding e quotas sobre tenancy já existente desde a primeira migration; não introduz tenant_id/organization_id nem redefine autorização.

## Resultado do sprint

SaaS operacional com UX de produto, governança por organização e controle de consumo.

## Contexto de produto

### Persona

Usuário final / administrador de organização

### História de usuário

Como usuário de uma organização, quero uma experiência guiada, com templates, variações, referências, permissões e limites claros de uso.

### Contexto

O produto operacional precisa sair do modo técnico e virar SaaS utilizável por usuários reais.

### Caso de uso

Admin cria organização, define membros/quotas; usuário faz onboarding, escolhe Quick Edit, usa template e gera variações.

## Escopo de execução

Completar onboarding, painel simplificado, prompt assistant, variações, biblioteca de prompts, painel de referências, microinterações, organizações/permissões e quotas.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2401](../issues/GEO-2401.md) | INTEGRAL | Onboarding | criar conta, projeto, escolher fonte e tutorial guiado. |
| [GEO-2402](../issues/GEO-2402.md) | INTEGRAL | Painel simplificado | Quick Edit, Guided Edit, Cleanup, Segment e Analyze. |
| [GEO-2403](../issues/GEO-2403.md) | INTEGRAL | Prompt assistant local | sugere prompt, transforma intenção em prompt técnico e registra prompt final. |
| [GEO-2404](../issues/GEO-2404.md) | INTEGRAL | Variações e escolha | gera variações, compara lado a lado, aceita uma e descarta outras. |
| [GEO-2405](../issues/GEO-2405.md) | INTEGRAL | Erros amigáveis | mensagens claras para fonte, licença, bandas, ROI, IA, VRAM e export. |
| [GEO-2406](../issues/GEO-2406.md) | INTEGRAL | Biblioteca de prompts | busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto. |
| [GEO-2407](../issues/GEO-2407.md) | INTEGRAL | Painel de referências | anexar/remover referência, visualizar miniatura, abrir preview, usar referência no job e registrar referência na auditoria. |
| [GEO-2408](../issues/GEO-2408.md) | INTEGRAL | Microinterações de geração | fases de processamento têm mensagens claras, progresso, estimativa, aviso de demora e ação de cancelar. |
| [GEO-2502](../issues/GEO-2502.md) | INTEGRAL | Organizações e permissões | owner, admin, editor, viewer e isolamento por organização. |
| [GEO-2503](../issues/GEO-2503.md) | INTEGRAL | Quotas | limite de jobs, área editada, storage, exportação e workers. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Projects`
- **Bounded Contexts envolvidos:** `Identity`, `Processing`, `Projects`, `AI`, `Catalog`, `Editing`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-2401;GEO-2402;GEO-2403;GEO-2404;GEO-2405;GEO-2406;GEO-2407;GEO-2408;GEO-2502;GEO-2503

| Partição | Issues |
|---|---:|
| AI | 1 |
| Catalog | 1 |
| Editing | 1 |
| PLATFORM | 1 |
| Identity | 2 |
| Processing | 2 |
| Projects | 2 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/identity`, `/contexts/processing`, `/contexts/projects`, `/contexts/ai`, `/contexts/catalog`, `/contexts/editing`, `/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Next.js, React, TypeScript, FastAPI, PostgreSQL, Redis, auth provider/JWT.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Product UX, frontend state, authz, quotas, templates, experiência de geração.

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

- Tenancy não nasce neste sprint; apenas administração/UX sobre estruturas A0.
- GEO-2406 é UX sobre registry de 2.2; GEO-2404 reutiliza decisão de GEO-1604.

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

## Sprint 2.9 — UX SaaS completa, multi-tenant e quotas

*Feito:* Não feito  

*Issues relacionadas:* GEO-2401, GEO-2402, GEO-2403, GEO-2404, GEO-2405, GEO-2406, GEO-2407, GEO-2408, GEO-2502, GEO-2503  

*Persona:* Usuário final / administrador de organização  

*História de usuário:* Como usuário de uma organização, quero uma experiência guiada, com templates, variações, referências, permissões e limites claros de uso.  

*Contexto:* O produto operacional precisa sair do modo técnico e virar SaaS utilizável por usuários reais.  

*Caso de uso:* Admin cria organização, define membros/quotas; usuário faz onboarding, escolhe Quick Edit, usa template e gera variações.  

*Tarefa:* Completar onboarding, painel simplificado, prompt assistant, variações, biblioteca de prompts, painel de referências, microinterações, organizações/permissões e quotas.  


*Issues detalhadas:*


- **GEO-2401 — Onboarding:** criar conta, projeto, escolher fonte e tutorial guiado.

- **GEO-2402 — Painel simplificado:** Quick Edit, Guided Edit, Cleanup, Segment e Analyze.

- **GEO-2403 — Prompt assistant local:** sugere prompt, transforma intenção em prompt técnico e registra prompt final.

- **GEO-2404 — Variações e escolha:** gera variações, compara lado a lado, aceita uma e descarta outras.

- **GEO-2405 — Erros amigáveis:** mensagens claras para fonte, licença, bandas, ROI, IA, VRAM e export.

- **GEO-2406 — Biblioteca de prompts:** busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto.

- **GEO-2407 — Painel de referências:** anexar/remover referência, visualizar miniatura, abrir preview, usar referência no job e registrar referência na auditoria.

- **GEO-2408 — Microinterações de geração:** fases de processamento têm mensagens claras, progresso, estimativa, aviso de demora e ação de cancelar.

- **GEO-2502 — Organizações e permissões:** owner, admin, editor, viewer e isolamento por organização.

- **GEO-2503 — Quotas:** limite de jobs, área editada, storage, exportação e workers.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* SaaS operacional com UX de produto, governança por organização e controle de consumo.  

*Skills:* Product UX, frontend state, authz, quotas, templates, experiência de geração.  

*Tecnologias:* Next.js, React, TypeScript, FastAPI, PostgreSQL, Redis, auth provider/JWT.  

*Arquivos/destinos:* `/apps/web/src/features/onboarding`, `/apps/web/src/features/templates`, `/apps/api/routes/organizations.py`, `/packages/domain/quotas`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md`](../../10-audit/phase-f-reviews/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md)
- **Ocorrências revisadas:** `10`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
