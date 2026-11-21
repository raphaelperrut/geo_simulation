# FOUND-0056 — Emitir gate A0 Ready for Implementation Planning

## Estado documental

- **Status de implementação:** `DONE` — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (ADR-084; expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`); referência: tarefa vmpipe 66307bf48876
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto.

## Dependências

FOUND-0055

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

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0056@A0.4` | `POLICY_OWNER` | Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0055`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0056.md`](../file-plans/FOUND-0056.md)
- **Estado:** o documento de gate e a evidência existem; nenhum runtime foi criado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Emitir gate A0 Ready for Implementation Planning” e no objetivo: Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Emitir gate A0 Ready for Implementation Planning” e no objetivo: Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Emitir gate A0 Ready for Implementation Planning” e no objetivo: Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Emitir gate A0 Ready for Implementation Planning” e no objetivo: Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Emitir gate A0 Ready for Implementation Planning” e no objetivo: Emitir `A0_EXIT`: após Fases A–G documentais válidas e A0.1–A0.4 `PASS`, permitir que o Owner decida se o Sprint 0.1 pode iniciar. Este gate não autoriza lançamento do piloto. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0056.md`](../test-plans/FOUND-0056.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED` — GATE-01/02/03/04/06 `PASS`, GATE-05 `WAIVED_BY_OWNER_SOLO_DEV`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0056/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0056.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0056.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` (tarefa vmpipe 66307bf48876); GATE-05 `WAIVED_BY_OWNER_SOLO_DEV`, não PASS. Decisão: [`A0_READY_FOR_IMPLEMENTATION_GATE.md`](../../10-audit/A0_READY_FOR_IMPLEMENTATION_GATE.md) (`GO_WITH_CONDITIONS`; não autoriza lançamento do piloto nem produção); evidência: [`review.json`](../../10-audit/evidence/FOUND-0056/A0.4/review.json).
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

<!-- PHASE_G_V2_GATE_START -->
## Emenda normativa — Fase G CTO Review revalidada v2

- A conclusão desta issue/sprint não autoriza automaticamente piloto ou produção.
- O `A0_EXIT` apenas permite ao Owner decidir o início do Sprint 0.1.
- `PILOT_LAUNCH` exige Sprint 1.12 e work packages mínimos em `PHASE_G_WORK_PACKAGES.csv` com evidência válida.
- `PRODUCTION` exige Sprint 3.5, todos os gates aplicáveis `PASS` e aprovação executiva.
- Evidência `NOT_EXECUTED`, `FAIL` ou `EXPIRED` mantém o gate bloqueado.
<!-- PHASE_G_V2_GATE_END -->
