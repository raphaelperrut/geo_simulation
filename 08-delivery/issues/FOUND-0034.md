# FOUND-0034 — Materializar Prompt Bundle Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir bundle reproduzível, hashes e compiler metadata.

## Dependências

FOUND-0006

## Referências obrigatórias

- **ADRs:** ADR-025
- **Contratos:** `05-contracts/PROMPT_BUNDLE.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test`, `make doctor` (82/82) e `pytest -m ai_conformance` (40 passed), exit code 0;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, nunca `PASS`; expira em `A0_1_EXIT`;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `AI`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Catalog`, `Editing`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** PromptBundle
- **Regra de ownership:** Entrada reproduzível para capacidades de IA.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/ai/domain`, `/contexts/ai/application`, `/contexts/ai/adapters`, `/contexts/ai/contracts-public`, `/contexts/ai/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `AI` | write owner e invariantes da issue | `/contexts/ai` | contrato/evento publicado |
| `Catalog` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/catalog` | ID opaco, snapshot ou evento versionado |
| `Editing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/editing` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->

## Especificação normativa — Fase E

- PromptBundle v2 cobre JSON canônico, autoria YAML segura, slots, artifact bindings, policy snapshots, routing/postprocess hints, quality checks, hash JCS, assinatura, herança, composição, compilação, validação e backward compatibility.
- O documento possui schema, fixtures JSON/YAML e regras de migração v1→v2.
- A especificação está `APPROVED`; binding de persistência e validação materializados nesta tarefa; compiler/storage runtime não são declarados.

## Definition of Done

Implementação `DONE` com os gates técnicos executados e aprovados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [x] validar PromptBundle pelo JSON Schema v2 e o perfil YAML seguro;
- [x] aplicar Slot Type System e política limitada de fallback;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0034@A0.3` | `IMPLEMENTATION_OWNER` | Definir bundle reproduzível, hashes e compiler metadata. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0006`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0034.md`](../file-plans/FOUND-0034.md)
- **Estado:** contrato, dataclass, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Prompt Bundle Contract” e no objetivo: Definir bundle reproduzível, hashes e compiler metadata. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Prompt Bundle Contract” e no objetivo: Definir bundle reproduzível, hashes e compiler metadata. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Prompt Bundle Contract” e no objetivo: Definir bundle reproduzível, hashes e compiler metadata. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Prompt Bundle Contract” e no objetivo: Definir bundle reproduzível, hashes e compiler metadata. |
| IA | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Prompt Bundle Contract” e no objetivo: Definir bundle reproduzível, hashes e compiler metadata. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0034.md`](../test-plans/FOUND-0034.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0034/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0034.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0034.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; expiração `A0_1_EXIT`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe a50671e91169.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

PromptPlan validado em PlannerResult passa pelo Template/Prompt Compiler e
produz PromptBundle versionado antes de qualquer edição. Saída livre do planner
nunca é PromptBundle nem entrada executável. Status e evidência histórica desta
FOUND permanecem inalterados.

## Handoff — tarefa vmpipe a50671e91169

- Owner AI; writer Codex/vmpipe. Sprint A0.3; requisito fundacional e ADR-025/ADR-081.
- Referência de publicação: tarefa vmpipe a50671e91169; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0034.md).
- Evidência, ambiente, baseline, hashes e comandos por criterion_id:
  [review.json](../../10-audit/evidence/FOUND-0034/A0.3/review.json).
- Contrato de persistência aditivo referencia schema v2; slots herdam tipos desse schema.
  JSON/YAML seguros, fallback fechado, frozen dataclass, Artifact/lineage e metadata de outbox.
- Banco/migration: N/A, somente binding; consumidores Catalog e Editing read-only.
- Limites: conformance PromptPlan→PromptBundle é projeção estática de contrato;
  compiler, assinatura, storage e publisher reais permanecem fora desta implementação.
  Hashes testados contra fixtures/golden restritos da Fase E; nenhuma nova canonicalização.
- Waiver: Owner único desenvolvedor, sem review independente fictício. Controles A0.1:
  solo-review pelo Owner antes da integração, testes negativos e positivos, diff isolado,
  BLOCKER/HIGH aberto impede integração; waiver expira em A0_1_EXIT.
- Próximo responsável: Owner para solo-review e vmpipe para publicação; não promove sprint/produto.
- Rollback pré-integração: restaurar somente diff desta tarefa; pós-integração:
  branch dedicada e git revert revisado, preservando evidência. Nenhum dado migrado.

Gate 04: `PASS`, com comandos normativos registrados no evidence bundle. O store pnpm foi direcionado por `PNPM_CONFIG_STORE_DIR` a uma cópia gravável do cache preparado; nenhuma versão ou check foi alterado. O waiver cobre somente o gate 05; integração depende do solo-review do Owner.
