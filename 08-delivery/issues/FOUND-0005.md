# FOUND-0005 — Gerar skeleton de domain e application

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#42](https://github.com/raphaelperrut/geo_simulation/pull/42).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `IMPLEMENTATION_COMPLETE_REVIEW_PENDING`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Criar apenas abstrações mínimas, sem inventar regra de produto.

## Dependências

FOUND-0001, FOUND-0003

## Referências obrigatórias

- **ADRs:** ADR-012
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Decisões do Owner e modo operacional

- `OD-F5-B1`: expansão aprovada para exatamente 42 paths (31 package markers e 11 paths de tooling, teste, documentação, evidência e projeções).
- `OD-F5-B2`: o único evidence bundle físico é `/10-audit/evidence/FOUND-0005/A0.1/review.json`.
- O validator vigente não resolve explicitamente fragmentos/JSON Pointer em `planned_evidence`; as projeções devem apontar somente para o arquivo físico `review.json`, com os seis IDs mantidos dentro do JSON e nas colunas próprias das matrizes.
- Modo: `IMPLEMENTATION / SINGLE_WRITER / DEDICATED_WORKTREE / AUTHORIZED_PATHS_ONLY / FAIL_CLOSED`.
- Governança: `CURRENT_SINGLE_OWNER_MODE`; `HUMAN_INDEPENDENT_REVIEW` permanece `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` ou `NOT_EXECUTED`, nunca `PASS`.
- Review posterior: no máximo duas rodadas amplas, no fluxo implementação → review → correção → re-review; depois disso, somente os achados anteriores e as linhas corrigidas.

### Resultado da implementação

- os 31 markers vazios foram materializados;
- generator e oito testes estruturais foram implementados;
- dez packages foram exercitados pelo Import Linter, sem ciclos ou imports proibidos;
- Fase F e Final Readiness permanecem `PASS`;
- review formal e review humana independente permanecem pendentes; nenhum estado de merge/encerramento é alegado;
- o `format-check` geral mantém uma falha preexistente isolada em `tools/toolchain/fixtures/valid.ts`; os dois novos módulos passam no Ruff format-check direcionado.

## File plan autorizado — 42 paths

```text
/contexts/__init__.py
/contexts/identity/__init__.py
/contexts/identity/domain/__init__.py
/contexts/identity/application/__init__.py
/contexts/projects/__init__.py
/contexts/projects/domain/__init__.py
/contexts/projects/application/__init__.py
/contexts/catalog/__init__.py
/contexts/catalog/domain/__init__.py
/contexts/catalog/application/__init__.py
/contexts/raster/__init__.py
/contexts/raster/domain/__init__.py
/contexts/raster/application/__init__.py
/contexts/editing/__init__.py
/contexts/editing/domain/__init__.py
/contexts/editing/application/__init__.py
/contexts/segmentation/__init__.py
/contexts/segmentation/domain/__init__.py
/contexts/segmentation/application/__init__.py
/contexts/ai/__init__.py
/contexts/ai/domain/__init__.py
/contexts/ai/application/__init__.py
/contexts/storage/__init__.py
/contexts/storage/domain/__init__.py
/contexts/storage/application/__init__.py
/contexts/processing/__init__.py
/contexts/processing/domain/__init__.py
/contexts/processing/application/__init__.py
/contexts/analysis/__init__.py
/contexts/analysis/domain/__init__.py
/contexts/analysis/application/__init__.py
/tools/scaffolding/generate_context_skeleton.py
/tools/scaffolding/tests/test_generate_context_skeleton.py
/10-audit/evidence/FOUND-0005/A0.1/review.json
/contexts/README.md
/08-delivery/issues/FOUND-0005.md
/08-delivery/file-plans/FOUND-0005.md
/08-delivery/test-plans/FOUND-0005.md
/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv
/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv
/10-audit/phase-f-validation.json
/10-audit/final-readiness-validation.json
```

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
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** Nenhum
- **Classificação:** `cross_context_foundation`
- **Aggregates/conceitos:** ArchitecturePolicy
- **Regra de ownership:** Estrutura e gates que governam todos os contextos; não possui dados de negócio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0005@A0.1` | `IMPLEMENTATION_OWNER` | Criar apenas abstrações mínimas, sem inventar regra de produto. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`, `FOUND-0003`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0005.md`](../file-plans/FOUND-0005.md)
- **Estado:** outputs materializados e validações de implementação concluídas; review formal permanece pendente.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Gerar skeleton de domain e application” e no objetivo: Criar apenas abstrações mínimas, sem inventar regra de produto. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Gerar skeleton de domain e application” e no objetivo: Criar apenas abstrações mínimas, sem inventar regra de produto. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Gerar skeleton de domain e application” e no objetivo: Criar apenas abstrações mínimas, sem inventar regra de produto. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Gerar skeleton de domain e application” e no objetivo: Criar apenas abstrações mínimas, sem inventar regra de produto. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Gerar skeleton de domain e application” e no objetivo: Criar apenas abstrações mínimas, sem inventar regra de produto. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0005.md`](../test-plans/FOUND-0005.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0005/A0.1/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0005.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0005.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `IMPLEMENTATION_COMPLETE_REVIEW_PENDING`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** a implementação e a review Codex ocorrerão em sessões separadas; a review Codex não equivale a review humana independente; `BLOCKER/HIGH` impede merge ou encerramento.
- **Timebox:** até 90 minutos por rodada ampla e no máximo duas rodadas amplas por issue.

### Rollback

Antes do merge, reverter somente os commits isolados desta branch ou abandonar a worktree dedicada. Depois do merge, criar branch própria e PR revisada com `git revert` do squash/merge SHA; nunca reescrever histórico nem apagar evidência.

<!-- PHASE_F_REVIEW_END -->
