# FOUND-0004 — Definir convenções de módulos e limite de tamanho

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#41](https://github.com/raphaelperrut/geo_simulation/pull/41).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `CORRECTIONS_READY_FOR_RE_REVIEW`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas.

## Dependências

FOUND-0001

## Referências obrigatórias

- **ADRs:** ADR-011, ADR-012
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

## Critérios específicos da revalidação

- [ ] aplicar alvo <400 linhas por arquivo, <50 por função e complexidade ciclomática ≤10;
- [ ] detectar duplicação e dead code;

## Decisões de implementação autorizadas

| ID | Decisão materializada |
|---|---|
| D-01 | linhas físicas; UTF-8; LF/CRLF normalizados; 399 passa e 400 falha |
| D-02 | full scan de roots principais; testes têm file-size warning; tooling legado intocado é auditado |
| D-03 | migrations manuais entram; generated somente por path/proveniência exatos |
| D-04 | Ruff C901 e ESLint complexity classic, máximo 10 |
| D-05 | denylist bloqueante e warning-list contextual; composition root/barrel exatos |
| D-06 | responsabilidade única permanece review semântico; somente sinais confiáveis são automatizados |
| D-07 | jscpd exato, 5 linhas, 50 tokens e threshold 0% |
| D-08 | dead code no alcance Ruff/typescript-eslint/tsc; Vulture/Knip deferidos |
| D-09 | exceções exatas, completas, expirantes/removíveis e fail-closed |
| D-10 | full scan é canônico; diff mode não o substitui |
| D-11 | nenhuma baseline infinita; dívida histórica de `/tools` gera `LEGACY_TOOLING_DEBT` |
| D-12 | errors bloqueiam; warnings não alteram exit code sem errors |
| D-13 | target `modularity`, scripts Node e entrypoint único |
| D-14 | doctor não executa full scan; nenhum refactor do doctor |
| D-15 | workflows sem mudança; CI remoto `DEFERRED_TO_GEO-0004` |
| D-16 | fonte humana existente, YAML machine-readable e `check_modularity.py` |

## Superfícies e contratos

API, banco, frontend, Geo e IA são `N/A`: a ocorrência altera somente
governança/tooling transversal de `PLATFORM`, que não é Bounded Context. A
issue canônica declara nenhum contrato específico aplicável; não há schema,
migration de dados, endpoint ou código de produto.

## Review single-owner

O fluxo usa `CODEX_REVIEW` técnico focado e controles compensatórios do gate
A0.1. `HUMAN_INDEPENDENT_REVIEW` permanece
`WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, nunca `PASS`. O waiver expira em
`A0_1_EXIT` e não autoriza piloto ou produção.

## CI e rollback

CI remoto permanece `DEFERRED_TO_GEO-0004`; `.github/workflows/*` não faz
parte do diff. Antes do merge, rollback atua somente na branch da issue.
Depois do merge, rollback usa branch dedicada e PR com `git revert`, preserva
evidência histórica e reexecuta os gates aplicáveis.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status da projeção Phase F |
|---|---|---|---:|---|
| `FOUND-0004@A0.1` | `IMPLEMENTATION_OWNER` | Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. | YES | `NOT_STARTED` |

`NOT_STARTED` acima é a projeção documental imutável exigida pelo validator da
Phase F; não é o ledger operacional. O estado operacional desta ficha está no
cabeçalho e na evidência agregada.

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** `FOUND-0008`, somente
  `PHASE_F_DERIVED_EXECUTION` para serialização e reutilização da toolchain;
  não é dependência normativa nem nativa do GitHub.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0004.md`](../file-plans/FOUND-0004.md)
- **Estado:** implementação materializada nos paths autorizados; projeções
  geradas exclusivamente pelos validators canônicos.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir convenções de módulos e limite de tamanho” e no objetivo: Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir convenções de módulos e limite de tamanho” e no objetivo: Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir convenções de módulos e limite de tamanho” e no objetivo: Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir convenções de módulos e limite de tamanho” e no objetivo: Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir convenções de módulos e limite de tamanho” e no objetivo: Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0004.md`](../test-plans/FOUND-0004.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** author validation concluída; review Codex focado ainda não
  iniciado e review humano independente permanece waiver explícito.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0004/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0004.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0004.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Estado operacional:** `CORRECTIONS_READY_FOR_RE_REVIEW`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
