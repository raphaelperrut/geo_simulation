# FOUND-0042 — Executar review independente dos contratos geo/IA

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 02409ad45fd9; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (waiver expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`); gate A0.3 `PASS_WITH_LIMITATIONS`; Geo/IA=TEST_ONLY
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Emitir gate PASS/FAIL antes do A0.4.

## Dependências

FOUND-0029, FOUND-0033, FOUND-0036, FOUND-0040, FOUND-0041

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
- **Bounded Contexts impactados:** `Raster`, `Catalog`, `AI`
- **Classificação:** `cross_context_review`
- **Aggregates/conceitos:** ConformanceEvidence
- **Regra de ownership:** Review transversal dos contratos geo e IA.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/platform/test-harness`, `/contexts/raster/tests`, `/contexts/catalog/tests`, `/contexts/ai/tests`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/platform/test-harness`, `/contexts/raster/tests`, `/contexts/catalog/tests`, `/contexts/ai/tests` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0042@A0.3` | `VALIDATION_OWNER` | Emitir gate PASS/FAIL antes do A0.4. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0029`, `FOUND-0033`, `FOUND-0036`, `FOUND-0040`, `FOUND-0041`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0042.md`](../file-plans/FOUND-0042.md)
- **Estado:** review em [`10-audit/reviews/A0.3_GEO_AI_CONTRACTS_REVIEW.md`](../../10-audit/reviews/A0.3_GEO_AI_CONTRACTS_REVIEW.md) e bundle `10-audit/evidence/FOUND-0042/A0.3/review.json`. Caminhos STALE `/tests/geo|ai/test_found_0042_...py` reconciliados (issue de review, sem teste novo). Nenhuma escrita em Raster/Catalog/AI.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente dos contratos geo/IA” e no objetivo: Emitir gate PASS/FAIL antes do A0.4. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente dos contratos geo/IA” e no objetivo: Emitir gate PASS/FAIL antes do A0.4. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente dos contratos geo/IA” e no objetivo: Emitir gate PASS/FAIL antes do A0.4. |
| Geo | `TEST_ONLY` | verifica esta superfície sem possuir sua implementação; decisão baseada em “Executar review independente dos contratos geo/IA” e no objetivo: Emitir gate PASS/FAIL antes do A0.4. |
| IA | `TEST_ONLY` | verifica esta superfície sem possuir sua implementação; decisão baseada em “Executar review independente dos contratos geo/IA” e no objetivo: Emitir gate PASS/FAIL antes do A0.4. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0042.md`](../test-plans/FOUND-0042.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0042/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0042.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0042.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Geospatial reviewer não autor + AI/ML reviewer não autor.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 02409ad45fd9; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
