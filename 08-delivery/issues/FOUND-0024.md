# FOUND-0024 — Definir política de retenção e garbage collection

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe f48675df61de; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (waiver expira em `A0_1_EXIT`); teste de banco não aplicável (Banco=CONTRACT)
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Especificar classes, tombstones, referências e safety window.

## Dependências

FOUND-0023

## Referências obrigatórias

- **ADRs:** ADR-021
- **Contratos:** `05-contracts/ARTIFACTS.md`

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
- **Bounded Context primário:** `Storage`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Processing`, `Raster`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** Artifact, ArtifactRelation, RetentionState
- **Regra de ownership:** Metadados, lineage, retenção e objeto persistido.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/storage/domain`, `/contexts/storage/application`, `/contexts/storage/adapters`, `/contexts/storage/contracts-public`, `/contexts/storage/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Storage` | write owner e invariantes da issue | `/contexts/storage` | contrato/evento publicado |
| `Processing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/processing` | ID opaco, snapshot ou evento versionado |
| `Raster` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/raster` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->

## Especificação normativa — Fase E

- Artifact Contract v2 define lifecycle, retention classes, tombstone, legal hold, lineage e validação por tipo.
- A especificação documental está `APPROVED`; contrato, domínio e testes de política de retenção/GC implementados em Storage (sem runtime de GC).
- Evidência: `05-contracts/ARTIFACTS.md`, schema/fixtures e `10-audit/PHASE_E_SPECIFICATION_MATRIX.csv`.

## Definition of Done

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [x] implementar classes ephemeral, project, audit, legal_hold, benchmark e model_cache;
- [x] garbage collection respeita lineage, legal hold e backups;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0024@A0.2` | `IMPLEMENTATION_OWNER` | Especificar classes, tombstones, referências e safety window. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0023`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0024.md`](../file-plans/FOUND-0024.md)
- **Estado:** `domain/retention.py` (RetentionPolicy versionada, GcCandidate, Tombstone; frozen, tenant + provenance) e contrato de persistência em Storage que estende FOUND-0023 por `$ref`, sem redefinir `retention_class`/`lifecycle` do `artifact.schema.json`; Processing e Raster não alterados; sem migration de runtime.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de retenção e garbage collection” e no objetivo: Especificar classes, tombstones, referências e safety window. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir política de retenção e garbage collection” e no objetivo: Especificar classes, tombstones, referências e safety window. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de retenção e garbage collection” e no objetivo: Especificar classes, tombstones, referências e safety window. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de retenção e garbage collection” e no objetivo: Especificar classes, tombstones, referências e safety window. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de retenção e garbage collection” e no objetivo: Especificar classes, tombstones, referências e safety window. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0024.md`](../test-plans/FOUND-0024.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `EXECUTED_WITH_LIMITATIONS`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0024/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0024.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0024.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Data/Migration Owner + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe f48675df61de; waiver do Owner para revisão independente.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
