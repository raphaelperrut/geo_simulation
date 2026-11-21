# FOUND-0054 — Criar doctor documental da arquitetura

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 12471f8048ac, `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Validar links, contagens, IDs, status e checksums.

## Dependências

FOUND-0053

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
- **Contratos:** Nenhum contrato novo; o doctor `10-audit/validate_architecture_docs.py` valida a documentação existente e não altera `contracts-manifest.json`.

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

## Critérios específicos da revalidação

- [x] validar JSON Schemas e exemplos válidos/inválidos;
- [x] verificar condicionantes AR-B01–AR-B12 e AR-H01–AR-H12;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0054@A0.4` | `POLICY_OWNER` | Validar links, contagens, IDs, status e checksums. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0053`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0054.md`](../file-plans/FOUND-0054.md)
- **Estado:** doctor, configuração, teste e evidência criados (`EXISTS`) pela tarefa vmpipe 12471f8048ac.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar doctor documental da arquitetura” e no objetivo: Validar links, contagens, IDs, status e checksums. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar doctor documental da arquitetura” e no objetivo: Validar links, contagens, IDs, status e checksums. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar doctor documental da arquitetura” e no objetivo: Validar links, contagens, IDs, status e checksums. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar doctor documental da arquitetura” e no objetivo: Validar links, contagens, IDs, status e checksums. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Criar doctor documental da arquitetura” e no objetivo: Validar links, contagens, IDs, status e checksums. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0054.md`](../test-plans/FOUND-0054.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED` pela tarefa vmpipe 12471f8048ac; resultados em `review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0054/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0054.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0054.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` (revisão humana independente `WAIVED_BY_OWNER_SOLO_DEV`, ADR-084).
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
