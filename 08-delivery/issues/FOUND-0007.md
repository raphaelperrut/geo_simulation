# FOUND-0007 — Definir ownership de migrations

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#45](https://github.com/raphaelperrut/geo_simulation/pull/45).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado da implementação

- **Ocorrência:** `FOUND-0007@A0.1`
- **Papel:** `IMPLEMENTATION_OWNER`
- **Status material:** `IMPLEMENTATION_COMPLETE / READY_FOR_CODEX_REVIEW`
- **Issue remota:** `#14` — aberta, milestone `A0.1`, Project `In progress`
- **Branch:** `foundation/FOUND-0007-migration-ownership`
- **Base:** `364201e4bfd6272bcdbab9c7c812a892f41c2ad1`
- **Merge:** `NOT_AUTHORIZED`
- **Review:** `CODEX_REVIEW=NOT_EXECUTED`; `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED`
- **Waiver:** `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é `PASS`

## Objetivo e limite

Materializar uma política machine-readable e executável de ownership de migrations por Bounded Context, com um DAG global, single-writer, expand/backfill/contract e gates de segurança/PostGIS. Esta ocorrência não materializa o runtime Alembic, migrations funcionais ou qualquer objeto de banco.

## Autoridade e autorização

- **ADR primário:** ADR-038.
- **ADRs relacionados:** ADR-014, ADR-041 e ADR-064.
- **Contrato específico:** `N/A`, conforme a issue canônica; policy e JSON Schema são artefatos de governança, não contrato público de produto.
- **Decisão do Owner de 2026-08-02:** expansão path-exact de cinco para 12 paths graváveis, registrada em [`../file-plans/FOUND-0007.md`](../file-plans/FOUND-0007.md).
- **Owner humano efetivo:** `@raphaelperrut` em modo single-owner, sem colapsar os papéis lógicos.

## Dependências

- `FOUND-0003` é a única dependência normativa e está satisfeita pela issue #10 e PR #38 integradas.

## Decisões materializadas

### Grafo e concorrência

- um único DAG global e uma futura tabela `alembic_version` global;
- diretórios físicos `/migrations/<context>/` preservam ownership local sem criar dez grafos;
- migrations são recurso de alta colisão com um writer lease para todo o grafo;
- revision IDs são globalmente únicos e branches stale reconciliam o head;
- múltiplos heads bloqueiam; duas revisions paralelas no mesmo head são proibidas;
- merge revision é exceção explícita, não fluxo normal;
- migration integrada ou aplicada em ambiente compartilhado é append-only.

### Ownership separado

Os papéis `migration_file_owner`, `database_object_owner`, `data_content_owner`, `deployment_execution_owner`, `graph_maintainer` e `security_gate_owner` são distintos. Os papéis lógicos mínimos são:

- `PLATFORM_DATABASE_MIGRATION_MAINTAINER`;
- `BOUNDED_CONTEXT_OWNER`;
- `APPLICATION_FEATURE_OWNER`;
- `OPERATIONS_DEPLOYMENT_OWNER`;
- `SECURITY_TENANT_GOVERNANCE`.

A acumulação temporária desses papéis por `@raphaelperrut` não transfere ownership semântico nem cria revisão humana independente.

### Contextos e cross-context

Os dez contextos canônicos são `identity`, `projects`, `catalog`, `raster`, `editing`, `segmentation`, `ai`, `storage`, `processing` e `analysis`. Cada contexto possui exatamente um schema, migration path e owner semântico homônimo. `PLATFORM` permanece escopo transversal, nunca Bounded Context.

- cada objeto possui exatamente um contexto owner;
- write, FK, trigger e cascade cross-context são proibidos por padrão;
- mudanças coordenadas usam revisions owner-specific;
- o maintainer coordena o grafo sem se tornar owner universal;
- escrita cross-context permanece proibida por padrão; qualquer mudança material do boundary exige ADR sucessor aceito, e decisão isolada do Owner é insuficiente.

### Convenções, classes e recuperação

- revision ID e filename usam timestamp UTC de 12 dígitos mais slug normalizado;
- metadata obrigatória registra contexto, schema, owners, classe, risco, recuperação, fase expand/backfill/contract, ticket e evidência;
- classes fechadas: `ADDITIVE_SAFE`, `COMPATIBILITY_SENSITIVE`, `DATA_BACKFILL`, `DESTRUCTIVE`, `OPERATIONALLY_RISKY`, `IRREVERSIBLE`, `SECURITY_SENSITIVE` e `GEOSPATIAL_SENSITIVE`;
- estados fechados: `EDIT_ALLOWED`, `REGENERATE_ALLOWED`, `APPEND_ONLY` e `FORWARD_FIX_ONLY`;
- recovery distingue downgrade compatível, expand/contract, forward-fix, backup e restore/PITR;
- o primeiro evento entre integração em `main` e aplicação em ambiente compartilhado torna a migration não editável.

### Dados, segurança e PostGIS

- schema migration, pequena data migration, backfill operacional, seeds, fixture, correção e one-shot/job assíncrono são categorias distintas;
- backfill grande nunca permanece numa migration transacional de deploy;
- mudanças destrutivas exigem expand/backfill/contract, backup e recuperação;
- RLS, roles, grants, `SECURITY DEFINER`, tenant isolation e audit tables usam gate elevado;
- extensão PostGIS, geometrias, SRID, GiST e SP-GiST usam gate elevado, metadata e plano de validação/recuperação.

## Entregáveis

- [x] policy JSON machine-readable;
- [x] JSON Schema Draft 2020-12 fechado;
- [x] checker Python stdlib, CLI read-only e fail-closed;
- [x] 25 testes focados positivos e negativos;
- [x] regressão completa, modularity, Phase F e Final Readiness estabilizados;
- [x] evidence bundle finalizado com hashes e comandos finais;
- [ ] commit, push e PR draft;
- [ ] review Codex segregado.

## Critérios de aceite

- [ ] não inventa requisito de produto ainda não aprovado na Fase B;
- [ ] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [ ] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [ ] evidências anexadas ao handoff.

| ID | Critério | Estado nesta sessão de implementação |
|---|---|---|
| `AC-FOUND-0007-GATE-01` | não inventa requisito de produto | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-02` | preserva tenancy, autorização, proveniência e imutabilidade aplicáveis | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-03` | sem ciclo, redundância ou módulo genérico sem owner | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-04` | checks aplicáveis passam | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-05` | revisão independente concluída | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` — nunca `PASS` |
| `AC-FOUND-0007-GATE-06` | evidência anexada ao handoff | `PASS_AUTHOR_VALIDATION` |

<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Bounded Context primário:** `N/A`.
- **Escopo transversal:** `PLATFORM` — explicitamente não é Bounded Context.
- **Classificação:** `cross_context_foundation`.
- **Conceito:** `ArchitecturePolicy`.
- **Regra de ownership:** a policy governa os contextos sem possuir dados de negócio; cada schema e objeto conserva seu contexto owner.
- **Destinos normativos:** `/platform/architecture/policies/`; `/tools/architecture/`.
- **Integração:** nenhum import interno, transação, FK ou write cross-schema é autorizado.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | policy, schema e harness sem write ownership de negócio | `/platform/architecture/policies/`; `/tools/architecture/` |

<!-- PHASE_C_DDD_END -->

## Superfícies

| Superfície | Modo | Justificativa |
|---|---|---|
| API | `N/A` | nenhum endpoint, modelo ou cliente |
| Banco | `CONTRACT` | policy de migrations sem schema ou runtime físico |
| Frontend | `N/A` | nenhuma UI |
| Geo | `N/A` | gates PostGIS são governança; nenhuma operação geoespacial é executada |
| IA | `N/A` | nenhum runtime ou modelo |

## Exclusões e itens deferidos

- Alembic, SQLAlchemy, psycopg, `alembic.ini`, `env.py` e revisions;
- PostgreSQL/PostGIS real, schemas, tabelas, roles, grants e RLS físicos;
- upgrade, downgrade, migration execution e drift ORM/database;
- workflow, dependency matrix e collision register;
- merge, fechamento da issue, Project Done e promoção de A0.

## Evidência, review e rollback

- **Bundle:** `/10-audit/evidence/FOUND-0007/A0.1/review.json`.
- **Review policy:** `REVIEW_TIMEBOX=90_MINUTES`, `MAX_BROAD_REVIEW_ROUNDS=2`, depois findings-only.
- **Threshold:** zero `BLOCKER` e zero `HIGH` para integração.
- **Rollback antes do merge:** abandonar/reverter somente o commit isolado da branch FOUND-0007.
- **Rollback após integração:** branch dedicada e `git revert` revisado; migrations aplicadas futuramente usam forward-fix/restore conforme classe.

## Definition of Done

A implementação fica pronta para review quando os checks obrigatórios, evidence bundle, commit, push e PR draft estiverem completos. A issue só pode ser marcada `DONE` após integração revisada; esta sessão não autoriza merge nem review independente.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Estado |
|---|---|---|---:|---|
| `FOUND-0007@A0.1` | `IMPLEMENTATION_OWNER` | policy, schema, checker, testes e evidência sem runtime | YES, após integração | `READY_FOR_CODEX_REVIEW` |

### Dependências

- `FOUND-0003` é a única dependência normativa e está satisfeita na baseline declarada.
- `FOUND-0002` permanece referência informativa, sem criar dependência derivada.
- A matriz de dependência e o registro de colisões permanecem `NO_CHANGE`; nenhuma colisão factual foi encontrada.

### Arquivos

- O file plan autoriza exatamente 12 paths graváveis e mantém cinco paths como `NO_CHANGE/INSPECT_ONLY`.
- Policy, schema, checker, testes, documentação e evidence bundle são artefatos desta ocorrência.
- As projeções `phase-f-validation.json` e `final-readiness-validation.json` são atualizadas exclusivamente pelos validadores canônicos.

### API, Banco, Frontend, Geo e IA

| Superfície | Classificação | Justificativa |
|---|---|---|
| API | `N/A` | Nenhum contrato de API é criado ou alterado. |
| Banco | `CONTRACT_ONLY` | A policy define ownership; banco, schemas, migrations e runtime permanecem inalterados. |
| Frontend | `N/A` | Nenhuma superfície de frontend é afetada. |
| Geo | `N/A` | Nenhuma regra geoespacial ou CRS é alterada. |
| IA | `N/A` | Nenhum modelo, manifest ou pipeline de IA é afetado. |

### Testes

- O test plan canônico é [`../test-plans/FOUND-0007.md`](../test-plans/FOUND-0007.md).
- Checker direto, 25 testes focados, regressão arquitetural completa, modularity e integridade textual são gates da implementação.
- Phase F e Final Readiness devem registrar somente resultados factuais produzidos pelos validadores canônicos.

### Artefatos

- Policy: `platform/architecture/policies/migration-ownership.json`.
- Schema: `platform/architecture/policies/migration-ownership.schema.json`.
- Checker: `tools/architecture/check_migration_ownership.py`.
- Evidência: `10-audit/evidence/FOUND-0007/A0.1/review.json`.

### Critérios

- Os seis critérios da ocorrência permanecem rastreados pela matriz e pelo test plan.
- `GATE-05` tem waiver explícito do Owner somente para a implementação A0.1; waiver não equivale a `PASS`.
- Resultado não executado permanece `NOT_EXECUTED` e resultado de autor não equivale a review independente.

### Review

- `CODEX_REVIEW=NOT_EXECUTED` e `INDEPENDENT_HUMAN_REVIEW=NOT_EXECUTED` nesta sessão de implementação.
- A próxima sessão de review deve ser separada, read-only e limitada ao diff e à evidência da implementação.
- `MERGE=NOT_AUTHORIZED`; a issue não pode ser encerrada antes da integração revisada.

<!-- PHASE_F_REVIEW_END -->
