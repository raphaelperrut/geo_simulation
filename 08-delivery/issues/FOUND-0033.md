# FOUND-0033 — Materializar Remote Source Gateway Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Separar view/read/cache/capture/process/export e adapters.

## Dependências

FOUND-0032

## Referências obrigatórias

- **ADRs:** ADR-024
- **Contratos:** `05-contracts/REMOTE_SOURCE.md`, `05-contracts/PROVIDER_POLICY.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test`, `make doctor`, `pytest -m contract_api` e `pytest -m geo`;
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

- [x] bloquear IP privado/loopback e revalidar redirects/DNS;
- [x] proibir HTTP direto a URL do usuário fora do gateway;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0033@A0.3` | `IMPLEMENTATION_OWNER` | Separar view/read/cache/capture/process/export e adapters. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0032`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0033.md`](../file-plans/FOUND-0033.md)
- **Estado:** contrato único, dataclasses frozen, adapter de validação estrutural (sem HTTP/egress) e fixtures materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Remote Source Gateway Contract” e no objetivo: Separar view/read/cache/capture/process/export e adapters. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Remote Source Gateway Contract” e no objetivo: Separar view/read/cache/capture/process/export e adapters. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Remote Source Gateway Contract” e no objetivo: Separar view/read/cache/capture/process/export e adapters. |
| Geo | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Remote Source Gateway Contract” e no objetivo: Separar view/read/cache/capture/process/export e adapters. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Remote Source Gateway Contract” e no objetivo: Separar view/read/cache/capture/process/export e adapters. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0033.md`](../test-plans/FOUND-0033.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e no evidence bundle da ocorrência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0033/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0033.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0033.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV`; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe a4e7671c9cef.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Handoff — tarefa vmpipe a4e7671c9cef

- Owner Catalog; writer Codex/vmpipe. Sprint A0.3; ADR-024.
- Referência de publicação: tarefa vmpipe a4e7671c9cef; PR e merge ainda não existem nesta entrega.
- Arquivos exatos e operações: [file plan](../file-plans/FOUND-0033.md).
- Evidência, ambiente, baseline e comandos por criterion_id: [review.json](../../10-audit/evidence/FOUND-0033/A0.3/review.json).
- Contrato único: reusa `remote-source.schema.json` (v1) por `$ref` ao objeto inteiro sem redeclarar `network_controls`; adiciona binding de Artifact, lineage, outbox (metadata-only, sem URL/headers/credenciais), tenancy, DataSource, LicenseAttestation e snapshot de política. O adapter só valida estruturalmente: o gateway é o único egresso e não é implementado aqui.
- Banco/migration: N/A; Raster e Storage permanecem consumidores read-only.
- Waiver: Owner único desenvolvedor, sem review independente fictício; expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- Rollback pré-integração: restaurar somente o diff desta tarefa; pós-integração: git revert revisado. Nenhum dado migrado.
