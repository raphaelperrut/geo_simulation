# FOUND-0038 — Materializar Capability Registry

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir capacidades estáveis, limites e maturidade.

## Dependências

FOUND-0037

## Referências obrigatórias

- **ADRs:** ADR-029
- **Contratos:** `05-contracts/CAPABILITY_REGISTRY.md`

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

- [x] publicar todos os campos normativos de capability;
- [x] filtrar licença, produção, VRAM, pixels e modalidades;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0038@A0.3` | `IMPLEMENTATION_OWNER` | Definir capacidades estáveis, limites e maturidade. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0037`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0038.md`](../file-plans/FOUND-0038.md)
- **Estado:** dois contratos (domínio e persistência), dataclasses frozen, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Capability Registry” e no objetivo: Definir capacidades estáveis, limites e maturidade. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Capability Registry” e no objetivo: Definir capacidades estáveis, limites e maturidade. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Capability Registry” e no objetivo: Definir capacidades estáveis, limites e maturidade. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Capability Registry” e no objetivo: Definir capacidades estáveis, limites e maturidade. |
| IA | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Capability Registry” e no objetivo: Definir capacidades estáveis, limites e maturidade. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0038.md`](../test-plans/FOUND-0038.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0038/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0038.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0038.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; expiração `A0_1_EXIT`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe aa67d73ad245.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.


## Handoff — tarefa vmpipe aa67d73ad245

- Owner AI; writer Codex/vmpipe. Sprint A0.3; ADR-029 e ADR-081 (não reaberta).
- Referência de publicação: tarefa vmpipe aa67d73ad245; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0038.md).
- Evidência, ambiente, baseline e comandos por criterion_id:
  [review.json](../../10-audit/evidence/FOUND-0038/A0.3/review.json).
- Dois contratos: domínio (coleção + filtros de 1ª classe `license_status`, `production_status`, `required_vram_mb`, `maximum_pixels`, `supported_modalities`, `tenant_allowlist`) e persistência (`$ref` + `schema_version` `1.1.0` + Artifact + lineage + outbox metadata-only). O schema compartilhado v1.1 não foi alterado.
- Identidade = operation (sem nomes de modelo); `EXPERIMENTAL` publicável e excluído do roteamento produtivo; modalidades publicadas ⊆ runtime.
- Banco/migration: N/A (modo `CONTRACT`; `integration_database` não aplicável); Processing e Catalog permanecem consumidores read-only.
- Waiver: Owner único desenvolvedor, sem review independente fictício; controles A0.1 mantidos; expira em A0_1_EXIT.
- Rollback pré-integração: restaurar somente diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

O registry publica as capabilities estáveis de planning, segmentação e edição
definidas pela ADR-081, sem nomes de modelos e sem ampliar modalidade do runtime.
`kimi-k3-in-c` permanece `EXPERIMENTAL`. Status/evidência não são reabertos.
