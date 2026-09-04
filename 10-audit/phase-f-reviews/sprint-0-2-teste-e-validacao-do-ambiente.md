# Revisão Sprint por Sprint — 0.2 — Teste e validação do ambiente

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `0.1`
- **Ocorrências de issue:** `5`; issues únicas: `5`

## Gate de entrada

- [ ] predecessores do DAG com `PASS` e evidência;
- [ ] dependências normativas e derivadas satisfeitas;
- [ ] ocorrência correta identificada para issues multi-sprint;
- [ ] planos de arquivo e teste aprovados, sem colisão de ownership;
- [ ] contratos, dados, licenças, modelos e hardware disponíveis quando aplicável;
- [ ] rollback e evidência definidos antes do início.

## Cobertura técnica do sprint

| Superfície | DIRECT | CONTRACT | TEST_ONLY | CONSUMER | N/A |
|---|---:|---:|---:|---:|---:|
| API | 1 | 0 | 0 | 0 | 4 |
| Banco | 1 | 0 | 0 | 0 | 4 |
| Frontend | 0 | 0 | 0 | 0 | 5 |
| Geo | 1 | 0 | 1 | 0 | 3 |
| IA | 1 | 0 | 0 | 0 | 4 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0004@0.2` | [GEO-0004](../../08-delivery/issues/GEO-0004.md) — Configurar CI | `VALIDATION_ONLY` | GEO-0001@0.1 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0004.md) | [plano](../../08-delivery/test-plans/GEO-0004.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0201@0.2` | [GEO-0201](../../08-delivery/issues/GEO-0201.md) — Configurar FastAPI | `VALIDATION_ONLY` | GEO-0001@0.1 [ISSUE_CLOSURE];GEO-0005@0.1 [OCCURRENCE_EVIDENCE] | [plano](../../08-delivery/file-plans/GEO-0201.md) | [plano](../../08-delivery/test-plans/GEO-0201.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0202@0.2` | [GEO-0202](../../08-delivery/issues/GEO-0202.md) — Configurar PostgreSQL + PostGIS | `VALIDATION_ONLY` | GEO-0001@0.1 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0202.md) | [plano](../../08-delivery/test-plans/GEO-0202.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1007@0.2` | [GEO-1007](../../08-delivery/issues/GEO-1007.md) — Model Manager | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-1007.md) | [plano](../../08-delivery/test-plans/GEO-1007.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2705@0.2` | [GEO-2705](../../08-delivery/issues/GEO-2705.md) — Harness de captura/exportação | `SMOKE_BASELINE` | — | [plano](../../08-delivery/file-plans/GEO-2705.md) | [plano](../../08-delivery/test-plans/GEO-2705.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-0-2-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-0-2-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-0-2-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-0-2-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-0-2-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

## Review de encerramento

- [ ] todas as ocorrências estão aprovadas no papel correto;
- [ ] nenhuma ocorrência intermediária encerrou issue multi-sprint;
- [ ] todos os critérios canônicos e gates do sprint possuem evidência;
- [ ] API, banco, frontend, Geo e IA foram reconciliados por modo semântico;
- [ ] arquivos alterados correspondem ao plano aprovado;
- [ ] migrations, contratos, clientes, fixtures, manifests e documentação estão sincronizados;
- [ ] rollback/restore e failure paths foram exercitados quando aplicável;
- [ ] reviewer independente emitiu `APPROVED` sem `BLOCKER/HIGH` aberto.

## Parecer da Fase F

O sprint possui revisão documental revalidada (`PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`), mas não está concluído. O status operacional permanece condicionado à execução, às evidências por `criterion_id` e ao encerramento correto das ocorrências multi-sprint.

## Satisfação occurrence-aware

Tabela derivada dos bindings da matriz de occurrences; B/F mantém a proveniência nas matrizes. OCCURRENCE_EVIDENCE exige somente a evidence da slice, não closure posterior. ISSUE_CLOSURE exige evidence da autoridade de encerramento. Pares não native-projectable continuam obrigatórios quando aplicáveis. Dependency-unblocked não promove Sprint futuro a Ready.
