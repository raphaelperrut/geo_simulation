# FOUND-0051 — Definir API-first e geração de clientes

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 8b16dd259bf4, `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Fixar versionamento, OpenAPI e compatibilidade de clientes.

## Dependências

FOUND-0006

## Referências obrigatórias

- **ADRs:** ADR-037
- **Contratos:** `05-contracts/API.md`

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato;
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [x] revisão independente concluída;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** `Identity`, `Projects`, `Catalog`, `Raster`, `Editing`, `Segmentation`, `AI`, `Storage`, `Processing`, `Analysis`
- **Classificação:** `integration_architecture`
- **Aggregates/conceitos:** PublicContract
- **Regra de ownership:** API e clientes são adapters; não formam contexto de domínio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0051@A0.4` | `IMPLEMENTATION_OWNER` | Fixar versionamento, OpenAPI e compatibilidade de clientes. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0006`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0051.md`](../file-plans/FOUND-0051.md)
- **Estado:** contrato OpenAPI estrutural, teste e evidência criados (`EXISTS`) pela tarefa vmpipe 8b16dd259bf4.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir API-first e geração de clientes” e no objetivo: Fixar versionamento, OpenAPI e compatibilidade de clientes. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir API-first e geração de clientes” e no objetivo: Fixar versionamento, OpenAPI e compatibilidade de clientes. |
| Frontend | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir API-first e geração de clientes” e no objetivo: Fixar versionamento, OpenAPI e compatibilidade de clientes. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir API-first e geração de clientes” e no objetivo: Fixar versionamento, OpenAPI e compatibilidade de clientes. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir API-first e geração de clientes” e no objetivo: Fixar versionamento, OpenAPI e compatibilidade de clientes. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0051.md`](../test-plans/FOUND-0051.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED` pela tarefa vmpipe 8b16dd259bf4; resultados em `review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0051/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0051.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0051.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + API Contract Owner + Frontend Lead.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` (revisão humana independente `WAIVED_BY_OWNER_SOLO_DEV`, ADR-084).
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
