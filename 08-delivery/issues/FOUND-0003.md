# FOUND-0003 — Materializar bounded contexts e owners

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#38](https://github.com/raphaelperrut/geo_simulation/pull/38).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `REMEDIATED_AWAITING_REREVIEW` — quatro
  findings do review do head `8661242` corrigidos pelo writer; validação
  independente, merge e pós-merge permanecem pendentes
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Mapear módulos, tabelas, eventos e responsáveis por contexto.

## Dependências

FOUND-0001

## Referências obrigatórias

- **ADRs:** ADR-041 — autoridade vigente; ADR-013 permanece somente como
  referência histórica, superseded por ADR-041
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato — `N/A`, nenhum
  contrato específico é alterado;
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Implementação writer — FOUND-0003@A0.1

- **Issue GitHub:** `#10`, aberta.
- **Baseline:** `9a4d4af8870a3fe0defda9a348bb1ab062f515ca`.
- **Branch:** `docs/FOUND-0003-bounded-contexts`.
- **Modelo:** dez Bounded Contexts canônicos; `PLATFORM` permanece superfície
  transversal não-BC.
- **Entregáveis:** registry de ownership, boundaries, dependências, relações
  cross-context e mappings de paths em
  `03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv` e
  `03-architecture/ddd/CONTEXT_DATA_OWNERSHIP.md`.
- **Evidência:** bundle consolidado
  `10-audit/evidence/FOUND-0003/A0.1/review.json`; arquivos individuais em
  `10-audit/evidence/FOUND-0003/gates/` não são usados.
- **Escopo negativo:** nenhum código funcional, endpoint, migration,
  enforcement, skeleton, reorganização de testes, harness, nested `AGENTS.md`
  ou pack por contexto foi criado.
- **Review:** o review independente do head
  `866124248a55ba15435a481b498b26f135e16296` foi executado com resultado
  `CHANGES_REQUIRED` (`1 HIGH`, `2 MEDIUM`, `1 LOW`). As correções estão
  `RESOLVED_BY_WRITER`; re-review independente, integração, fechamento da
  issue e qualquer estado pós-merge permanecem pendentes.
- **CI remota:** é observada por head da PR e não constitui propriedade
  atemporal deste documento. No cutoff do head revisado `8661242`, os checks
  `validate` e `pr-title` concluíram com `SUCCESS`; para o novo head, consultar
  o check rollup autoritativo da PR #38.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [x] evidências anexadas ao handoff.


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
| `FOUND-0003@A0.1` | `IMPLEMENTATION_OWNER` | Mapear módulos, tabelas, eventos e responsáveis por contexto. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0003.md`](../file-plans/FOUND-0003.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar bounded contexts e owners” e no objetivo: Mapear módulos, tabelas, eventos e responsáveis por contexto. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar bounded contexts e owners” e no objetivo: Mapear módulos, tabelas, eventos e responsáveis por contexto. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar bounded contexts e owners” e no objetivo: Mapear módulos, tabelas, eventos e responsáveis por contexto. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar bounded contexts e owners” e no objetivo: Mapear módulos, tabelas, eventos e responsáveis por contexto. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar bounded contexts e owners” e no objetivo: Mapear módulos, tabelas, eventos e responsáveis por contexto. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0003.md`](../test-plans/FOUND-0003.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0003/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0003.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0003.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `NOT_STARTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
