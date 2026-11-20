# FOUND-0039 — Materializar Routing Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir seleção determinística, rejected candidates e fallback.

## Dependências

FOUND-0037, FOUND-0038

## Referências obrigatórias

- **ADRs:** ADR-030
- **Contratos:** `05-contracts/ROUTING.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test` e `pytest -m ai_conformance`, exit code 0;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`), nunca `PASS`; expira em `A0_1_EXIT`;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `AI`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Processing`, `Catalog`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** AIBackend, Capability, RoutingPolicy, ModelManifest
- **Regra de ownership:** Modelos, capacidades e roteamento de IA.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/ai/domain`, `/contexts/ai/application`, `/contexts/ai/adapters`, `/contexts/ai/contracts-public`, `/contexts/ai/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `AI` | write owner e invariantes da issue | `/contexts/ai` | contrato/evento publicado |
| `Processing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/processing` | ID opaco, snapshot ou evento versionado |
| `Catalog` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/catalog` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [x] roteamento determinístico e auditável;
- [x] mostrar backend efetivo e limitar fallback;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0039@A0.3` | `IMPLEMENTATION_OWNER` | Definir seleção determinística, rejected candidates e fallback. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0037`, `FOUND-0038`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0039.md`](../file-plans/FOUND-0039.md)
- **Estado:** contrato único de decisão/política, dataclasses frozen, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| IA | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0039.md`](../test-plans/FOUND-0039.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0039/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0039.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0039.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; expiração `A0_1_EXIT`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 7716aedf4fe8.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.


## Handoff — tarefa vmpipe 7716aedf4fe8

- Owner AI; writer Codex/vmpipe. Sprint A0.3; ADR-030 e ADR-081 (não reaberta).
- Referência de publicação: tarefa vmpipe 7716aedf4fe8; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0039.md).
- Evidência, ambiente, baseline e comandos por criterion_id:
  [review.json](../../10-audit/evidence/FOUND-0039/A0.3/review.json).
- Contrato único de decisão/política: admissões separadas de planner, segmenter e editor (`$ref` ao `routing.schema.json`), editor elegível só com PlannerResult/policy/capability/schema/Mask Artifact/PromptBundle válidos, limite de fallback vindo do PromptBundle, fallback sempre visível (backend efetivo + motivo + histórico), experimental não substitui produção, `decision_hash` reproduzível. O schema compartilhado não foi alterado.
- Banco/migration: N/A (modo `CONTRACT`; `integration_database` não aplicável); Processing e Catalog permanecem consumidores read-only.
- Waiver: Owner único desenvolvedor, sem review independente fictício; controles A0.1 mantidos; expira em A0_1_EXIT.
- Rollback pré-integração: restaurar somente diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

Router admite separadamente planner, segmentador e editor. Qwen só executa após
todos os contratos e artefatos intermediários válidos; fallback nunca é
silencioso. Status/evidência histórica não são alterados.
