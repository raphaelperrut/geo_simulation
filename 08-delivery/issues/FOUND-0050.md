# FOUND-0050 — Definir backup, restore e consistência

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe fd2e1afdd993, `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Planejar cobertura de banco, objetos, configs e manifests.

## Dependências

FOUND-0015, FOUND-0025

## Referências obrigatórias

- **ADRs:** ADR-039
- **Contratos:** `contexts/storage/contracts-public/found_0050_definir_backup_restore_e_consistencia_persistence.json` (JSON Schema 2020-12; estende o tenancy do FOUND-0023 por `$ref`), projetado em `05-contracts/` e registrado no `contracts-manifest.json`. Domínio em `contexts/storage/domain/backup.py`.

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
- **Bounded Context primário:** `Storage`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Identity`, `Processing`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** BackupSet, RestorePoint
- **Regra de ownership:** Recuperação de estado persistido e artefatos.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/storage/domain`, `/contexts/storage/application`, `/contexts/storage/adapters`, `/contexts/storage/contracts-public`, `/contexts/storage/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Storage` | write owner e invariantes da issue | `/contexts/storage` | contrato/evento publicado |
| `Identity` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/identity` | ID opaco, snapshot ou evento versionado |
| `Processing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/processing` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0050@A0.4` | `IMPLEMENTATION_OWNER` | Planejar cobertura de banco, objetos, configs e manifests. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0015`, `FOUND-0025`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0050.md`](../file-plans/FOUND-0050.md)
- **Estado:** contrato, domínio, testes, fixtures e evidência criados (`EXISTS`) pela tarefa vmpipe fd2e1afdd993.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir backup, restore e consistência” e no objetivo: Planejar cobertura de banco, objetos, configs e manifests. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir backup, restore e consistência” e no objetivo: Planejar cobertura de banco, objetos, configs e manifests. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir backup, restore e consistência” e no objetivo: Planejar cobertura de banco, objetos, configs e manifests. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir backup, restore e consistência” e no objetivo: Planejar cobertura de banco, objetos, configs e manifests. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir backup, restore e consistência” e no objetivo: Planejar cobertura de banco, objetos, configs e manifests. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0050.md`](../test-plans/FOUND-0050.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED` pela tarefa vmpipe fd2e1afdd993; resultados em `review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0050/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0050.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0050.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Data/Migration Owner + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` (revisão humana independente `WAIVED_BY_OWNER_SOLO_DEV`, ADR-084).
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
