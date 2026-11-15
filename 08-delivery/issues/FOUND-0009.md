# FOUND-0009 — Configurar testes por camada e package

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#317](https://github.com/raphaelperrut/geo_simulation/pull/317).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `NOT_STARTED`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Separar unit, contract, integration e E2E com marcadores claros.

## Dependências

FOUND-0001

## Referências obrigatórias

- **ADRs:** ADR-012
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [ ] artefato técnico/documental versionado;
- [ ] ownership e fronteiras explícitos;
- [ ] testes ou validações automatizadas adequadas ao escopo;
- [ ] exemplos válidos e inválidos quando houver contrato;
- [ ] riscos, lacunas, migration e rollback registrados;
- [ ] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [ ] não inventa requisito de produto ainda não aprovado na Fase B;
- [ ] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [ ] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [ ] evidências anexadas ao handoff.

## Escopo de execução fundacional — FOUND-0009@A0.1

- **Decisão do dono:** a taxonomia de marcadores do `/pytest.ini` tem exatamente 6 marcadores: `unit`, `contract_api`, `integration_database`, `geo`, `ai_conformance`, `e2e`. O test plan deve ser coerente com essa taxonomia.
- **Perfis normativos:** `make lint`, `make typecheck`, `make test`.
- **Arquivos do plano:** `/pytest.ini` (owner QA), `/playwright.config.ts` (owner QA/Frontend), `/tests/README.md` (owner QA, reflete o `/pytest.ini`), documentos `08-delivery/{issues,test-plans,file-plans}/FOUND-0009.md` e `/10-audit/evidence/FOUND-0009/A0.1/review.json`.
- **Evidência por gate:** `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-0X.json` (X=01..06).
- **Limite:** escopo estritamente fundacional; nenhuma funcionalidade de produto, e mudança fora do plano exige owner, justificativa e novo review.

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
| `FOUND-0009@A0.1` | `IMPLEMENTATION_OWNER` | Separar unit, contract, integration e E2E com marcadores claros. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0009.md`](../file-plans/FOUND-0009.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar testes por camada e package” e no objetivo: Separar unit, contract, integration e E2E com marcadores claros. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar testes por camada e package” e no objetivo: Separar unit, contract, integration e E2E com marcadores claros. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar testes por camada e package” e no objetivo: Separar unit, contract, integration e E2E com marcadores claros. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar testes por camada e package” e no objetivo: Separar unit, contract, integration e E2E com marcadores claros. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar testes por camada e package” e no objetivo: Separar unit, contract, integration e E2E com marcadores claros. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0009.md`](../test-plans/FOUND-0009.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0009/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0009.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0009.md`;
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
