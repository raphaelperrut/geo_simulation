# FOUND-0047 — Definir métricas e traces ponta a ponta

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe e7232154f23e, `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Propagar IDs de workflow/operação/job/tentativa e tenant.

## Dependências

FOUND-0046

## Referências obrigatórias

- **ADRs:** ADR-034
- **Contratos:** `N/A` conforme a issue canônica. A convenção é registrada no domínio e nos testes de Processing.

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make doctor`, `make test` e `pytest -m contract_api`, exit code 0;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (ADR-084), nunca `PASS`; expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Processing`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `AI`, `Storage`
- **Classificação:** `platform_application`
- **Aggregates/conceitos:** QualityGate, DiagnosticBundle, ExecutionTelemetry
- **Regra de ownership:** Qualidade e observabilidade da execução.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/processing/domain`, `/contexts/processing/application`, `/contexts/processing/adapters`, `/contexts/processing/contracts-public`, `/contexts/processing/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Processing` | write owner e invariantes da issue | `/contexts/processing` | contrato/evento publicado |
| `AI` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/ai` | ID opaco, snapshot ou evento versionado |
| `Storage` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/storage` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0047@A0.4` | `IMPLEMENTATION_OWNER` | Propagar IDs de workflow/operação/job/tentativa e tenant. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0046`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0047.md`](../file-plans/FOUND-0047.md)
- **Estado:** domínio de tracing e métricas e testes materializados em `/contexts/processing`; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Definir métricas e traces ponta a ponta” e no objetivo: Propagar IDs de workflow/operação/job/tentativa e tenant. |
| Banco | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Definir métricas e traces ponta a ponta” e no objetivo: Propagar IDs de workflow/operação/job/tentativa e tenant. |
| Frontend | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Definir métricas e traces ponta a ponta” e no objetivo: Propagar IDs de workflow/operação/job/tentativa e tenant. |
| Geo | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Definir métricas e traces ponta a ponta” e no objetivo: Propagar IDs de workflow/operação/job/tentativa e tenant. |
| IA | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Definir métricas e traces ponta a ponta” e no objetivo: Propagar IDs de workflow/operação/job/tentativa e tenant. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0047.md`](../test-plans/FOUND-0047.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0047/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0047.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0047.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV`; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe e7232154f23e.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

## Handoff — tarefa vmpipe e7232154f23e

- Owner Processing, sprint A0.4 e ADR-034. Código e testes em `/contexts/processing`.
- Referência de publicação: tarefa vmpipe e7232154f23e; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0047.md).
- Evidência, ambiente e comandos por criterion_id: [review.json](../../10-audit/evidence/FOUND-0047/A0.4/review.json).
- Convenção (sem contrato/schema, só código e testes): `TraceContext` frozen com `tenant_id` e `correlation_id` (envelope da FOUND-0026) obrigatórios e `workflow_id`/`operation_id`/`job_id`/`attempt_id` opacos e hierárquicos; carrier fechado (deny-by-default) e rejeição de carrier de outro tenant; métricas com rótulos fechados, `tenant_id` obrigatório, sem `job_id`/`attempt_id` como rótulo (cardinalidade) e nomes/unidades padronizados.
- Banco/migration: N/A. Divergência das rows DELIVERY stale registrada no file plan.
- Waiver: Owner único desenvolvedor, sem review independente fictício; expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- Rollback pré-integração: restaurar somente o diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->
