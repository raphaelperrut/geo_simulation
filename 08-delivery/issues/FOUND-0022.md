# FOUND-0022 — Definir máquina de estados e cancelamento

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe fc51c62fb5cf; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver expira em `A0_1_EXIT`); teste de banco não aplicável (Banco=CONTRACT)
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Codificar transições válidas, timeout e cancelamento cooperativo.

## Dependências

FOUND-0020

## Referências obrigatórias

- **ADRs:** ADR-019
- **Contratos:** `05-contracts/JOBS.md`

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

## Resolução normativa da Fase B

- Estados canônicos de `Job`: `PENDING`, `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCEL_REQUESTED`, `CANCELLED`, `TIMED_OUT` e `BLOCKED`, conforme ADR-019.
- `CANCELLING` passa a ser fase de progresso, não estado persistido; `LEASED` é condição de lease; `COMPLETED_AFTER_CANCEL_REQUEST` é disposição de conclusão, não estado.
- Substituir os critérios específicos conflitantes pelos enums canônicos e testar transições, lease, cancelamento e promoção compare-and-set.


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

- [x] implementar `PENDING`, `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCEL_REQUESTED`, `CANCELLED`, `TIMED_OUT` e `BLOCKED`;
- [x] modelar `CANCELLING` como fase, lease como metadado e `COMPLETED_AFTER_CANCEL_REQUEST` como disposição;
- [x] verificar cancel token nos seis checkpoints normativos;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0022@A0.2` | `IMPLEMENTATION_OWNER` | Codificar transições válidas, timeout e cancelamento cooperativo. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0020`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0022.md`](../file-plans/FOUND-0022.md)
- **Estado:** `domain/job_state_machine.py` (mapa único de transições, timeout por `lease_expires_at`, `CancelToken` nos 6 checkpoints, auditoria de transições rejeitadas) e contrato em Processing; Job/TaskAttempt/enum (FOUND-0020) e CAS/`publication_version` (FOUND-0021) reutilizados sem recriar; `QUEUED<->BLOCKED` e `RUNNING->BLOCKED` são premissa declarada; `workflow-execution.schema.json` não redefinido; Storage não alterado; sem migration de runtime.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir máquina de estados e cancelamento” e no objetivo: Codificar transições válidas, timeout e cancelamento cooperativo. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir máquina de estados e cancelamento” e no objetivo: Codificar transições válidas, timeout e cancelamento cooperativo. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir máquina de estados e cancelamento” e no objetivo: Codificar transições válidas, timeout e cancelamento cooperativo. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir máquina de estados e cancelamento” e no objetivo: Codificar transições válidas, timeout e cancelamento cooperativo. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir máquina de estados e cancelamento” e no objetivo: Codificar transições válidas, timeout e cancelamento cooperativo. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0022.md`](../test-plans/FOUND-0022.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0022/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0022.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0022.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + API Contract Owner + Data/Migration Owner.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe fc51c62fb5cf; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
