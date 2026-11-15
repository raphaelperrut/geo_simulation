# FOUND-0014 — Executar review independente da fundação modular

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe f717f0bbc70c; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expiração `A0_1_EXIT`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — execução documental concluída sob waiver; resultados factuais no bundle, sem promoção de sprint
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Emitir gate PASS/FAIL antes de A0.2 e A0.3.

## Dependências

FOUND-0001, FOUND-0002, FOUND-0003, FOUND-0010

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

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
- [ ] lint/typecheck/test/doctor aplicáveis passam — GATE-04=`NOT_PASS_ENVIRONMENT`: doctor exit 1, única falha lock:pnpm-official-offline; não é PASS; DONE documental autorizado pelo Owner.
- [ ] revisão independente — exceção registrada: `WAIVED_BY_OWNER_FOR_A0_1`, nunca PASS;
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

DONE documental autorizado pelo Owner nesta tarefa; publicação e integração ficam a cargo do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0014@A0.1` | `VALIDATION_OWNER` | Emitir gate PASS/FAIL antes de A0.2 e A0.3. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`, `FOUND-0002`, `FOUND-0003`, `FOUND-0010`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0014.md`](../file-plans/FOUND-0014.md)
- **Estado:** review e evidence bundle materializados; sem runtime nesta ocorrência.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente da fundação modular” e no objetivo: Emitir gate PASS/FAIL antes de A0.2 e A0.3. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente da fundação modular” e no objetivo: Emitir gate PASS/FAIL antes de A0.2 e A0.3. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente da fundação modular” e no objetivo: Emitir gate PASS/FAIL antes de A0.2 e A0.3. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente da fundação modular” e no objetivo: Emitir gate PASS/FAIL antes de A0.2 e A0.3. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Executar review independente da fundação modular” e no objetivo: Emitir gate PASS/FAIL antes de A0.2 e A0.3. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0014.md`](../test-plans/FOUND-0014.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados por critério no test plan e review.json; GATE-04 depende dos exits reais, GATE-05 WAIVED_BY_OWNER_FOR_A0_1.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0014/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0014.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0014.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** review produzida pelo agente sob waiver do Owner; Codex review != review humano independente; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Handoff

Review, findings, controles solo-review, comandos, resultados e rollback: [review](../../10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md). Contratos específicos e migrations: N/A conforme referências obrigatórias; nenhuma mudança de produto. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
