# FOUND-0055 — Executar Architecture Conformance Review

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 5b209183aebe; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (waiver expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`); gate A0.4 `PASS_WITH_LIMITATIONS`; Geo/IA=TEST_ONLY
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis.

## Dependências

FOUND-0043, FOUND-0047, FOUND-0049, FOUND-0054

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
- **Bounded Contexts impactados:** `Identity`, `Projects`, `Catalog`, `Raster`, `Editing`, `Segmentation`, `AI`, `Storage`, `Processing`, `Analysis`
- **Classificação:** `cross_context_governance`
- **Aggregates/conceitos:** ConformanceEvidence
- **Regra de ownership:** Governança e gate transversal.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/platform/test-harness`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/platform/test-harness`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0055@A0.4` | `VALIDATION_OWNER` | Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0043`, `FOUND-0047`, `FOUND-0049`, `FOUND-0054`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0055.md`](../file-plans/FOUND-0055.md)
- **Estado:** review em [`10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md`](../../10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md) e bundle `10-audit/evidence/FOUND-0055/A0.4/review.json`. Caminhos STALE `/tests/geo|ai/test_found_0055_...py` reconciliados (issue de review, sem teste novo). Ampliação de CI autorizada pelo Owner em `.github/workflows/architecture-boundaries.yml` (somente acréscimos). Contextos somente leitura.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar Architecture Conformance Review” e no objetivo: Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar Architecture Conformance Review” e no objetivo: Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar Architecture Conformance Review” e no objetivo: Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |
| Geo | `TEST_ONLY` | verifica esta superfície sem possuir sua implementação; decisão baseada em “Executar Architecture Conformance Review” e no objetivo: Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |
| IA | `TEST_ONLY` | verifica esta superfície sem possuir sua implementação; decisão baseada em “Executar Architecture Conformance Review” e no objetivo: Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0055.md`](../test-plans/FOUND-0055.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0055/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0055.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0055.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Geospatial reviewer não autor + AI/ML reviewer não autor + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 5b209183aebe; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
