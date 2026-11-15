# FOUND-0013 — Atualizar AGENTS e context packs para A0

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#35](https://github.com/raphaelperrut/geo_simulation/pull/35).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `READY_FOR_INTEGRATION_SINGLE_OWNER_EXCEPTION`
  — implementação writer, self-review do Owner, review Codex em sessão
  independente e controles compensatórios concluídos; merge autorizado pelo
  Owner sem alegação de review humano independente
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos.

## Dependências

FOUND-0001

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos: `N/A`, pois a issue não altera contrato;
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam — toolchain, testes e
  validators passam após integração da correção de EOL pela issue #36 / PR #37;
- [ ] revisão independente concluída —
  `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é `PASS`;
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
| `FOUND-0013@A0.1` | `IMPLEMENTATION_OWNER` | Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. | YES | `IN_PROGRESS` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0013.md`](../file-plans/FOUND-0013.md)
- **Estado:** implementação documental materializada somente nos paths
  autorizados; não há mudança de runtime.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Atualizar AGENTS e context packs para A0” e no objetivo: Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Atualizar AGENTS e context packs para A0” e no objetivo: Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Atualizar AGENTS e context packs para A0” e no objetivo: Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Atualizar AGENTS e context packs para A0” e no objetivo: Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Atualizar AGENTS e context packs para A0” e no objetivo: Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0013.md`](../test-plans/FOUND-0013.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** testes writer executados e evidence bundle criado; review humano
  independente está `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem equivalência
  a `PASS`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0013/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0013.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0013.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `READY_FOR_INTEGRATION_SINGLE_OWNER_EXCEPTION`.
- **Saída operacional:** integração autorizada pelo Owner no modo
  `OWNER_SINGLE_OWNER_EXCEPTION`.
- **Segregação:** não há revisor humano independente elegível; nenhum revisor
  fictício foi registrado e `GATE-05` não foi promovido para `PASS`;
  `BLOCKER/HIGH` continua impedindo merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Implementação writer — FOUND-0013@A0.1

### Escopo materializado

- `AGENTS.md` adota regras permanentes concisas e roteamento determinístico;
- `domain-contexts.md` funciona como guard DDD externo;
- autoridade é separada por domínio, sem precedência linear global;
- seleção segue ocorrência → etapa → sessão → papel → superfície →
  `MANDATORY` → `CONDITIONAL` → `OPTIONAL`;
- sessões `PLANNING`, `IMPLEMENTATION`, `REVIEW` e `POST_MERGE` possuem entrada,
  permissões, proibições, parada e saída distintas;
- `PLATFORM` e superfícies sem pack físico encaminham diretamente às fontes
  aplicáveis e não criam Bounded Context;
- estado transitório foi removido do `AGENTS.md`.

### Paths da ocorrência

O diff da PR contém exatamente oito paths efetivos autorizados pelo file plan;
os dois paths de projeção autorizados que permaneceram byte-idênticos não
integram o diff. O writer não adiciona path funcional, não altera `CODEOWNERS`,
workflows, validators, schemas, contratos ou migrations. Os outros sete
context packs permanecem byte-idênticos à baseline.

### Decisões e deferimentos

As decisões Owner `DR-01` a `DR-13` registradas no file plan foram aplicadas.
Nested `AGENTS.md`, packs definitivos por Bounded Context, ownership DDD e
mappings definitivos permanecem `DEFERRED_TO_FOUND_0003`.

### Testes, critérios e review

- testes documentais `AG-01..10`, `CP-01..16` e `GV-01..08`: `PASS` (`34/34`);
- suíte `10-audit/tests`: `PASS` (`57/57`);
- contract registry, Fase F e Final Readiness: `PASS`;
- format-check, lint, typecheck e doctor: `PASS`; doctor `81/81`;
- a falha CRLF anteriormente observada foi resolvida pela issue #36 / PR #37,
  squash merge `436be67035ff86e73ce5bb016db2c62b27866e71`; `valid.ts` mantém o blob
  `b9139d6b7628c8f98f72277846e526b5a2afda84` e permanece fora do diff;
- `GATE-01`, `GATE-02`, `GATE-03` e `GATE-06`: satisfeitos pela evidência
  writer;
- `GATE-04`: `PASS` após execução factual sobre a main integrada;
- `GATE-05`: `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; self-review, Codex
  review e Owner review não equivalem a review humano independente, e waiver
  não é `PASS`.

### Exceção single-owner para integração

- `repository_mode=SINGLE_OWNER`;
- `independent_human_reviewer_available=false`;
- `reason=PROJECT_SOLO_NO_ELIGIBLE_EXTERNAL_REVIEWER`;
- `owner_self_review_completed=true`;
- `codex_independent_session_review_completed=true`;
- `ci_and_validators_completed=true`;
- `waiver_is_pass=false`;
- `human_independent_review=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`;
- decisão explícita de `@raphaelperrut`: autorizar integração e encerramento da
  ocorrência em modo single-owner, sem revisor fictício e sem alegação de
  aprovação humana independente.

Controles compensatórios: head remoto fixado, leitura integral do diff em
sessão Codex separada, exatamente oito paths no diff, zero `BLOCKER/HIGH`,
toolchain, suíte `57/57`, contract registry, Final Readiness e CI verdes.

### Riscos, rollback e handoff

Risco residual: assurance reduzida e erro humano de roteamento continuam
possíveis porque não houve review humano independente e as regras são
documentais. Antes da integração, descartar ou reverter somente os commits
desta branch. Depois da integração, usar branch dedicada, `git revert`,
regeneração canônica das projeções e nova validação; nunca reescrever histórico.

A PR pode sair de draft e ser integrada após os checks remotos obrigatórios.
A issue GitHub permanece aberta até `PR MERGED`, main validada e pós-merge
verde. Esta exceção não promove A0.1, piloto ou produção.
