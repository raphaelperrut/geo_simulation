# Revisão Sprint por Sprint — 1.11 — Exportação básica, observabilidade e harness mínimo

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.4;1.10`
- **Ocorrências de issue:** `9`; issues únicas: `9`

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
| API | 1 | 1 | 0 | 0 | 7 |
| Banco | 0 | 0 | 0 | 2 | 7 |
| Frontend | 1 | 1 | 0 | 6 | 1 |
| Geo | 2 | 0 | 4 | 1 | 2 |
| IA | 0 | 0 | 3 | 2 | 4 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2301@1.11` | [GEO-2301](../../08-delivery/issues/GEO-2301.md) — Export PNG composto | `IMPLEMENTATION_OWNER` | GEO-1601@1.10 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2301.md) | [plano](../../08-delivery/test-plans/GEO-2301.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2302@1.11` | [GEO-2302](../../08-delivery/issues/GEO-2302.md) — Export GeoTIFF composto | `IMPLEMENTATION_OWNER` | GEO-1601@1.10 [ISSUE_CLOSURE];GEO-0505@1.5 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2302.md) | [plano](../../08-delivery/test-plans/GEO-2302.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2304@1.11` | [GEO-2304](../../08-delivery/issues/GEO-2304.md) — Pacote de auditoria | `MVP_BASELINE` | GEO-0903@1.8 [ISSUE_CLOSURE];GEO-1004@1.9 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2304.md) | [plano](../../08-delivery/test-plans/GEO-2304.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2601@1.11` | [GEO-2601](../../08-delivery/issues/GEO-2601.md) — Logs estruturados | `IMPLEMENTATION_OWNER` | GEO-0902@1.8 [CONTRACT_AND_INTEGRATION_GATE] | [plano](../../08-delivery/file-plans/GEO-2601.md) | [plano](../../08-delivery/test-plans/GEO-2601.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2606@1.11` | [GEO-2606](../../08-delivery/issues/GEO-2606.md) — Taxonomia de erros | `IMPLEMENTATION_OWNER` | FOUND-0044@A0.4 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2606.md) | [plano](../../08-delivery/test-plans/GEO-2606.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2701@1.11` | [GEO-2701](../../08-delivery/issues/GEO-2701.md) — Dataset de regressão | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-2701.md) | [plano](../../08-delivery/test-plans/GEO-2701.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2702@1.11` | [GEO-2702](../../08-delivery/issues/GEO-2702.md) — Runner de benchmark | `IMPLEMENTATION_OWNER` | GEO-2701@1.11 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2702.md) | [plano](../../08-delivery/test-plans/GEO-2702.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2703@1.11` | [GEO-2703](../../08-delivery/issues/GEO-2703.md) — Scorecard | `IMPLEMENTATION_OWNER` | GEO-2702@1.11 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2703.md) | [plano](../../08-delivery/test-plans/GEO-2703.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2705@1.11` | [GEO-2705](../../08-delivery/issues/GEO-2705.md) — Harness de captura/exportação | `HARNESS_OWNER` | GEO-0501@1.5 [ISSUE_CLOSURE];GEO-0503@1.5 [ISSUE_CLOSURE];GEO-0505@1.5 [ISSUE_CLOSURE];GEO-2302@1.11 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2705.md) | [plano](../../08-delivery/test-plans/GEO-2705.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-11-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-11-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-11-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-11-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-11-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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

A demo de GEO-2304@1.11 exige que imagem visual AI-modified falhe fechada sem
marcação, seja detectável/verificável, preserve validade geoespacial e exponha
o tutorial mínimo. Interoperabilidade/recovery/robustez avançados ficam em 2.8.

## Satisfação occurrence-aware

Tabela derivada dos bindings da matriz de occurrences; B/F mantém a proveniência nas matrizes. OCCURRENCE_EVIDENCE exige somente a evidence da slice, não closure posterior. ISSUE_CLOSURE exige evidence da autoridade de encerramento. Pares não native-projectable continuam obrigatórios quando aplicáveis. Dependency-unblocked não promove Sprint futuro a Ready.
