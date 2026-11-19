# FOUND-0037 — Materializar AI Backend Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Criar interface normalizada sem tipos específicos de modelo.

## Dependências

FOUND-0006

## Referências obrigatórias

- **ADRs:** ADR-028
- **Contratos:** `05-contracts/AI_BACKEND.md`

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

## Critérios específicos da Fase E

- [x] adapter implementa exatamente `supports()`, `estimate()`, `execute()`, `validate()` e `publish()`;
- [x] conformance harness cobre idempotência, cancelamento, erro, staging, validação e publicação compare-and-set;

## Especificação normativa — Fase E

- Todo adapter implementa exatamente `supports()`, `estimate()`, `execute()`, `validate()` e `publish()`.
- Descriptor, envelopes, idempotência, retry, cancelamento, erro, segurança, conformance e binding Python de referência estão em `05-contracts/AI_BACKEND.md` e `05-contracts/reference/ai_backend_protocol.py`.
- A especificação está `APPROVED`; binding de persistência, domínio, adapter de validação estrutural e conformance harness materializados nesta tarefa; execução real de modelos, storage e dispatcher não são declarados.

## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0037@A0.3` | `IMPLEMENTATION_OWNER` | Criar interface normalizada sem tipos específicos de modelo. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0006`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0037.md`](../file-plans/FOUND-0037.md)
- **Estado:** contrato, dataclasses frozen, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar AI Backend Contract” e no objetivo: Criar interface normalizada sem tipos específicos de modelo. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar AI Backend Contract” e no objetivo: Criar interface normalizada sem tipos específicos de modelo. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar AI Backend Contract” e no objetivo: Criar interface normalizada sem tipos específicos de modelo. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar AI Backend Contract” e no objetivo: Criar interface normalizada sem tipos específicos de modelo. |
| IA | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar AI Backend Contract” e no objetivo: Criar interface normalizada sem tipos específicos de modelo. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0037.md`](../test-plans/FOUND-0037.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0037/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0037.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0037.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; expiração `A0_1_EXIT`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 801fec7a1eae.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.


## Handoff — tarefa vmpipe 801fec7a1eae

- Owner AI; writer Codex/vmpipe. Sprint A0.3; ADR-028 e ADR-081 (emenda aprovada, não reaberta).
- Referência de publicação: tarefa vmpipe 801fec7a1eae; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0037.md).
- Evidência, ambiente, baseline e comandos por criterion_id:
  [review.json](../../10-audit/evidence/FOUND-0037/A0.3/review.json).
- Contrato de persistência aditivo reusa por `$ref` o descriptor e o wire; `interface_methods` fixo em 5
  e `$defs` não são redeclarados. `PlannerResult.v1` é referenciado por `contract_ref`, sem embutir schema.
- Banco/migration: N/A (modo `CONTRACT`); Processing e Catalog permanecem consumidores read-only.
- Limites: execução de modelo, assinatura, storage e dispatcher reais permanecem fora desta implementação.
- Waiver: Owner único desenvolvedor, sem review independente fictício; controles A0.1 mantidos; expira em A0_1_EXIT.
- Rollback pré-integração: restaurar somente diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

AIBackend passa a enquadrar também o estágio independente de planning. O modelo
concreto permanece atrás do contrato; Planner publica PlannerResult validado e
não pixels. `kimi-k3-in-c` é textual/local e não recebe imagem diretamente.
Status e evidência histórica desta FOUND permanecem inalterados.
