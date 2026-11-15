# FOUND-0012 — Criar templates de handoff e rollback fundacional

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#320](https://github.com/raphaelperrut/geo_simulation/pull/320).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Exigir evidências, comandos, riscos e retorno em toda entrega.

## Dependências

Nenhuma dependência fundacional explícita.

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato; (N/A: sem contrato específico)
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam; (`make lint`, `make typecheck`, `make test`, `make doctor` — alvo `make test` criado, ver file plan)
- [ ] revisão independente concluída; (`NOT_EXECUTED`, pendente)
- [ ] evidências anexadas ao handoff. (`PARTIAL`: comandos, hashes e correlation no `review.json`; arquivos por gate em `gates/` não gerados, pois o file plan não os exige)


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** Nenhum
- **Classificação:** `cross_context_foundation`
- **Aggregates/conceitos:** ArchitecturePolicy
- **Regra de ownership:** Estrutura e gates que governam todos os contextos; não possui dados de negócio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0012@A0.1` | `IMPLEMENTATION_OWNER` | Exigir evidências, comandos, riscos e retorno em toda entrega. | YES | `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW` |

### Dependências

- **Dependências normativas da Fase B:** nenhuma explícita.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0012.md`](../file-plans/FOUND-0012.md)
- **Estado:** `HANDOFF.md` e `ROLLBACK.md` em `/07-templates` e o `review.json` existem; `make test` foi adicionado ao `Makefile` (ampliação registrada no file plan).
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar templates de handoff e rollback fundacional” e no objetivo: Exigir evidências, comandos, riscos e retorno em toda entrega. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar templates de handoff e rollback fundacional” e no objetivo: Exigir evidências, comandos, riscos e retorno em toda entrega. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar templates de handoff e rollback fundacional” e no objetivo: Exigir evidências, comandos, riscos e retorno em toda entrega. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar templates de handoff e rollback fundacional” e no objetivo: Exigir evidências, comandos, riscos e retorno em toda entrega. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar templates de handoff e rollback fundacional” e no objetivo: Exigir evidências, comandos, riscos e retorno em toda entrega. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0012.md`](../test-plans/FOUND-0012.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** GATE-01..04 `PASS_LOCAL`, GATE-05 `NOT_EXECUTED`, GATE-06 `PARTIAL` (evidência em `review.json`).

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0012/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0012.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0012.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`; Tech Lead + QA + SRE/Operations pendentes.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
