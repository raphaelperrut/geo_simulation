# FOUND-0028 — Executar review independente de tenancy e execução

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 0a0345830d34; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver expira em `A0_1_EXIT`); gate A0.2 `PASS_WITH_LIMITATIONS`; Banco=TEST_ONLY (fakes in-memory)
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Emitir gate PASS/FAIL antes do A0.3.

## Dependências

FOUND-0015, FOUND-0016, FOUND-0027

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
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
- **Bounded Contexts impactados:** `Identity`, `Processing`, `Storage`
- **Classificação:** `cross_context_review`
- **Aggregates/conceitos:** ConformanceEvidence
- **Regra de ownership:** Review transversal sem ownership de dados de negócio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/platform/test-harness`, `/contexts/identity/tests`, `/contexts/processing/tests`, `/contexts/storage/tests`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/platform/test-harness`, `/contexts/identity/tests`, `/contexts/processing/tests`, `/contexts/storage/tests` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0028@A0.2` | `VALIDATION_OWNER` | Emitir gate PASS/FAIL antes do A0.3. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0015`, `FOUND-0016`, `FOUND-0027`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0028.md`](../file-plans/FOUND-0028.md)
- **Estado:** review em [`10-audit/reviews/A0.2_TENANCY_EXECUTION_REVIEW.md`](../../10-audit/reviews/A0.2_TENANCY_EXECUTION_REVIEW.md) e bundle `10-audit/evidence/FOUND-0028/A0.2/review.json`. Caminho STALE `/tests/integration/database/...` reconciliado (issue de review, sem teste novo). Nenhuma escrita em Identity/Processing/Storage.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente de tenancy e execução” e no objetivo: Emitir gate PASS/FAIL antes do A0.3. |
| Banco | `TEST_ONLY` | verifica esta superfície sem possuir sua implementação; decisão baseada em “Executar review independente de tenancy e execução” e no objetivo: Emitir gate PASS/FAIL antes do A0.3. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente de tenancy e execução” e no objetivo: Emitir gate PASS/FAIL antes do A0.3. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente de tenancy e execução” e no objetivo: Emitir gate PASS/FAIL antes do A0.3. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente de tenancy e execução” e no objetivo: Emitir gate PASS/FAIL antes do A0.3. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0028.md`](../test-plans/FOUND-0028.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0028/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0028.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0028.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 0a0345830d34; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
