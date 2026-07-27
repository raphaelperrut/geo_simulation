# FOUND-0013 — Atualizar AGENTS e context packs para A0

## Estado documental

- **Status de implementação:** `IN_PROGRESS` — implementação writer concluída;
  review separado e merge permanecem pendentes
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
- **Estado:** testes writer executados e evidence bundle criado; review
  independente permanece `NOT_EXECUTED`.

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
- **Implementação:** `IN_PROGRESS` — pronta para review separado.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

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

O universo autorizado permanece com os dez paths exatos do file plan. O diff
writer não adiciona path funcional, não altera `CODEOWNERS`, workflows,
validators, schemas, contratos ou migrations. Os outros sete context packs
permanecem byte-idênticos à baseline.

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
- `GATE-05`: `NOT_EXECUTED`; self-review, Codex review e Owner review não
  equivalem a review humano independente.

### Riscos, rollback e handoff

Risco residual: erro humano de roteamento continua possível porque as regras
são documentais; review separado deve reproduzir os oráculos e confirmar links,
escopo e ausência de staleness. Antes da integração, descartar ou reverter
somente os commits desta branch. Depois da integração, usar branch dedicada,
`git revert`, regeneração canônica das projeções e nova validação; nunca
reescrever histórico.

A saída writer é uma PR draft para review separado. A issue GitHub permanece
aberta; esta sessão não declara `DONE`, `CLOSED`, `POST_MERGE_VALIDATED`, merge
ou promoção de A0.1.
