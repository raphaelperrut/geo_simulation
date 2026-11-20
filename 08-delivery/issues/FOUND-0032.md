# FOUND-0032 — Materializar Provider Policy Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Codificar capacidades, decisões, attestations e snapshots.

## Dependências

FOUND-0016

## Referências obrigatórias

- **ADRs:** ADR-009, ADR-024
- **Contratos:** `05-contracts/PROVIDER_POLICY.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test`, `make doctor` e `pytest -m geo`;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV`, expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, nunca `PASS` (ADR-084);
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Catalog`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Raster`, `Storage`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** DataSource, ProviderPolicy, LicenseAttestation
- **Regra de ownership:** Cadastro, política e acesso a fontes.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/catalog/domain`, `/contexts/catalog/application`, `/contexts/catalog/adapters`, `/contexts/catalog/contracts-public`, `/contexts/catalog/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Catalog` | write owner e invariantes da issue | `/contexts/catalog` | contrato/evento publicado |
| `Raster` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/raster` | ID opaco, snapshot ou evento versionado |
| `Storage` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/storage` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [x] implementar as capacidades explícitas da ProviderPolicy — as 7 booleanas já declaradas no schema compartilhado (fonte normativa; nenhuma capacidade nova inventada), `maximum_cache_ttl_seconds`, `required_attestation` e decisões `ALLOW`/`DENY`/`REQUIRE_ATTESTATION`;
- [x] Google Satellite fica visual-only por baseline;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0032@A0.3` | `IMPLEMENTATION_OWNER` | Codificar capacidades, decisões, attestations e snapshots. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0016`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0032.md`](../file-plans/FOUND-0032.md)
- **Estado:** contrato único, dataclasses frozen, adapter de validação e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Provider Policy Contract” e no objetivo: Codificar capacidades, decisões, attestations e snapshots. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Provider Policy Contract” e no objetivo: Codificar capacidades, decisões, attestations e snapshots. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Provider Policy Contract” e no objetivo: Codificar capacidades, decisões, attestations e snapshots. |
| Geo | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Provider Policy Contract” e no objetivo: Codificar capacidades, decisões, attestations e snapshots. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Provider Policy Contract” e no objetivo: Codificar capacidades, decisões, attestations e snapshots. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0032.md`](../test-plans/FOUND-0032.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0032/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0032.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0032.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV`; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 7c8e64a6d113.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

## Handoff — tarefa vmpipe 7c8e64a6d113

- Owner Catalog; writer Codex/vmpipe. Sprint A0.3; ADR-009, ADR-024.
- Referência de publicação: tarefa vmpipe 7c8e64a6d113; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0032.md).
- Evidência, ambiente, baseline e comandos por criterion_id: [review.json](../../10-audit/evidence/FOUND-0032/A0.3/review.json).
- Contrato único: reusa `provider-policy.schema.json` (v1) por `$ref` sem redeclarar enums/capabilities; adiciona binding de Artifact, lineage, outbox (metadata-only), tenancy, DataSource e LicenseAttestation. Baseline Google Satellite: apenas `can_view=true`, `required_attestation=true`, `default_decision=DENY`.
- Banco/migration: N/A; Raster e Storage permanecem consumidores read-only. Divergência da row DELIVERY (geo-primitives) registrada no file plan.
- Waiver: Owner único desenvolvedor, sem review independente fictício; expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- Rollback pré-integração: restaurar somente o diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.

<!-- PHASE_F_REVIEW_END -->
