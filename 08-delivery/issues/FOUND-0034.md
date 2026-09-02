# FOUND-0034 — Materializar Prompt Bundle Contract

## Estado documental

- **Status de implementação:** `NOT_STARTED`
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
- A especificação está `APPROVED`; compiler/persistência permanecem `NOT_STARTED`.

## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [ ] validar PromptBundle pelo JSON Schema v2 e o perfil YAML seguro;
- [ ] aplicar Slot Type System e política limitada de fallback;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0034@A0.3` | `IMPLEMENTATION_OWNER` | Definir bundle reproduzível, hashes e compiler metadata. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0006`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0034.md`](../file-plans/FOUND-0034.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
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
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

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

- **Reviewers mínimos:** Tech Lead + QA independente + AI/ML reviewer não autor.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `NOT_STARTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

PromptPlan validado em PlannerResult passa pelo Template/Prompt Compiler e
produz PromptBundle versionado antes de qualquer edição. Saída livre do planner
nunca é PromptBundle nem entrada executável. Status e evidência histórica desta
FOUND permanecem inalterados.
