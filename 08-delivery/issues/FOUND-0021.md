# FOUND-0021 — Definir idempotência e fingerprints

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 956fddefe8c1; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver expira em `A0_1_EXIT`); teste de banco não aplicável (Banco=CONTRACT)
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Normalizar keys, dedup window, replay e efeitos externos.

## Dependências

FOUND-0019, FOUND-0020

## Referências obrigatórias

- **ADRs:** ADR-018
- **Contratos:** `05-contracts/WORKFLOW_EXECUTION.md`, `05-contracts/JOBS.md`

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
- **Bounded Context primário:** `Processing`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Storage`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** WorkflowRun, Operation, Job, TaskAttempt
- **Regra de ownership:** Execução assíncrona, transações e eventos de execução.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/processing/domain`, `/contexts/processing/application`, `/contexts/processing/adapters`, `/contexts/processing/contracts-public`, `/contexts/processing/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Processing` | write owner e invariantes da issue | `/contexts/processing` | contrato/evento publicado |
| `Storage` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/storage` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [ ] persistir idempotency_key, operation_fingerprint, input_hash e attempt_number;
- [ ] promover output oficial por compare-and-set;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0021@A0.2` | `IMPLEMENTATION_OWNER` | Normalizar keys, dedup window, replay e efeitos externos. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0019`, `FOUND-0020`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0021.md`](../file-plans/FOUND-0021.md)
- **Estado:** semântica de idempotência (normalização de key/fingerprint, janela de dedup, replay sem novos efeitos, CAS do output oficial com `publication_version` monotonic dentro do UnitOfWork) e contrato em Processing; Job/TaskAttempt (FOUND-0020) não redeclarados; máquina de estados/cancelamento (FOUND-0022) não modelada; `workflow-execution.schema.json` não redefinido; sem migration de runtime nem ORM; Storage não alterado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir idempotência e fingerprints” e no objetivo: Normalizar keys, dedup window, replay e efeitos externos. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir idempotência e fingerprints” e no objetivo: Normalizar keys, dedup window, replay e efeitos externos. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir idempotência e fingerprints” e no objetivo: Normalizar keys, dedup window, replay e efeitos externos. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir idempotência e fingerprints” e no objetivo: Normalizar keys, dedup window, replay e efeitos externos. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir idempotência e fingerprints” e no objetivo: Normalizar keys, dedup window, replay e efeitos externos. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0021.md`](../test-plans/FOUND-0021.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0021/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0021.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0021.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + API Contract Owner + Data/Migration Owner + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 956fddefe8c1; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
