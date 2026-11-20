# FOUND-0030 — Definir primitives tela–mapa–raster–pixel

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Centralizar transformações e testes numéricos conhecidos.

## Dependências

FOUND-0029

## Referências obrigatórias

- **ADRs:** ADR-005, ADR-023
- **Contratos:** `05-contracts/GEOSPATIAL_REFERENCE.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test` e `pytest -m geo`, exit code 0;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`), nunca `PASS`; expira em `A0_1_EXIT`;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Raster`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Storage`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** RasterDataset, GridSpec, PatchSpec, TilePyramid
- **Regra de ownership:** Semântica geoespacial e raster.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/raster/domain`, `/contexts/raster/application`, `/contexts/raster/adapters`, `/contexts/raster/contracts-public`, `/contexts/raster/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Raster` | write owner e invariantes da issue | `/contexts/raster` | contrato/evento publicado |
| `Storage` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/storage` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0030@A0.3` | `IMPLEMENTATION_OWNER` | Centralizar transformações e testes numéricos conhecidos. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0029`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0030.md`](../file-plans/FOUND-0030.md)
- **Estado:** contrato único, dataclasses frozen, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir primitives tela–mapa–raster–pixel” e no objetivo: Centralizar transformações e testes numéricos conhecidos. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir primitives tela–mapa–raster–pixel” e no objetivo: Centralizar transformações e testes numéricos conhecidos. |
| Frontend | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir primitives tela–mapa–raster–pixel” e no objetivo: Centralizar transformações e testes numéricos conhecidos. |
| Geo | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir primitives tela–mapa–raster–pixel” e no objetivo: Centralizar transformações e testes numéricos conhecidos. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir primitives tela–mapa–raster–pixel” e no objetivo: Centralizar transformações e testes numéricos conhecidos. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0030.md`](../test-plans/FOUND-0030.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0030/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0030.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0030.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; expiração `A0_1_EXIT`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 9f91737632b8.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

## Handoff — tarefa vmpipe 9f91737632b8

- Owner Raster; writer Codex/vmpipe. Sprint A0.3; ADR-005 e ADR-023.
- Referência de publicação: tarefa vmpipe 9f91737632b8; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0030.md).
- Evidência, ambiente, baseline e comandos por criterion_id:
  [review.json](../../10-audit/evidence/FOUND-0030/A0.3/review.json).
- Contrato único: reusa `geospatial-reference.schema.json` (v1) por `$ref` sem redeclarar `$defs`/enums; define tela (CSS px, origem top-left, y para baixo), mapa (EPSG:3857 só de visualização), semântica de pixel explícita (pixel-is-area/point = `grid_alignment`), cadeia fixa SCREEN→MAP→CRS→RASTER→PIXEL compartilhada por geometria e máscara e golden tests re-executados pelo adapter. Regra ausente (CRS sem transformação, convenção implícita, grade rotacionada declarada como north-up) é blocker.
- Banco/migration: N/A; Storage permanece consumidor read-only e não foi escrito. Divergência das rows DELIVERY (geo-primitives e apps/web) registrada no file plan.
- Waiver: Owner único desenvolvedor, sem review independente fictício; controles A0.1 mantidos; expira em A0_1_EXIT.
- Rollback pré-integração: restaurar somente diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->
