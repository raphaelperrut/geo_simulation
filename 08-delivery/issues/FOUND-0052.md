# FOUND-0052 — Definir fronteira do cliente GIS opcional

## Estado documental

- **Status de implementação:** `DONE` — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (ADR-084; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`); referência: tarefa vmpipe ca6b3ab36799
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Documentar consumo por API/OGC/artefatos sem acesso privilegiado.

## Dependências

FOUND-0051

## Referências obrigatórias

- **ADRs:** ADR-040
- **Contratos:** `05-contracts/API.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [x] revisão independente concluída;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** `Identity`, `Projects`, `Catalog`, `Raster`, `Editing`, `Segmentation`, `AI`, `Storage`, `Processing`, `Analysis`
- **Classificação:** `integration_architecture`
- **Aggregates/conceitos:** PublicContract
- **Regra de ownership:** API e clientes são adapters; não formam contexto de domínio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/contexts/identity/tests`, `/contexts/projects/tests`, `/contexts/catalog/tests`, `/contexts/raster/tests`, `/contexts/editing/tests`, `/contexts/segmentation/tests`, `/contexts/ai/tests`, `/contexts/storage/tests`, `/contexts/processing/tests`, `/contexts/analysis/tests` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0052@A0.4` | `IMPLEMENTATION_OWNER` | Documentar consumo por API/OGC/artefatos sem acesso privilegiado. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0051`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0052.md`](../file-plans/FOUND-0052.md)
- **Estado:** contrato `GIS-CLIENT-BOUNDARY.md` e evidência criados (tarefa vmpipe ca6b3ab36799); sem runtime.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir fronteira do cliente GIS opcional” e no objetivo: Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir fronteira do cliente GIS opcional” e no objetivo: Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir fronteira do cliente GIS opcional” e no objetivo: Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir fronteira do cliente GIS opcional” e no objetivo: Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir fronteira do cliente GIS opcional” e no objetivo: Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0052.md`](../test-plans/FOUND-0052.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED`; resultados em `10-audit/evidence/FOUND-0052/A0.4/review.json`; GATE-05 é waiver, não PASS.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0052/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0052.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0052.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + API Contract Owner + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` com waiver solo-dev (ADR-084).
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
