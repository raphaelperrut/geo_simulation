# Revisão Sprint por Sprint — 2.6 — PowerPaint para inserção/substituição mascarada e benchmark

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.9;1.10`
- **Ocorrências de issue:** `3`; issues únicas: `3`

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
| API | 0 | 0 | 0 | 0 | 3 |
| Banco | 0 | 0 | 0 | 0 | 3 |
| Frontend | 1 | 0 | 0 | 0 | 2 |
| Geo | 2 | 0 | 1 | 0 | 0 |
| IA | 2 | 0 | 1 | 0 | 0 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-1401@2.6` | [GEO-1401](../../08-delivery/issues/GEO-1401.md) — Adapter PowerPaint | `IMPLEMENTATION_OWNER` | GEO-1001@1.9 [CONTRACT_AND_INTEGRATION_GATE];GEO-1007@0.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1401.md) | [plano](../../08-delivery/test-plans/GEO-1401.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1402@2.6` | [GEO-1402](../../08-delivery/issues/GEO-1402.md) — Replace Feature | `IMPLEMENTATION_OWNER` | GEO-1401@2.6 [ISSUE_CLOSURE];GEO-0703@1.7 [ISSUE_CLOSURE];GEO-0902@1.8 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1402.md) | [plano](../../08-delivery/test-plans/GEO-1402.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1403@2.6` | [GEO-1403](../../08-delivery/issues/GEO-1403.md) — Benchmark PowerPaint vs Qwen | `VALIDATION_OWNER` | GEO-2702@1.11 [ISSUE_CLOSURE];GEO-1401@2.6 [ISSUE_CLOSURE];GEO-1402@2.6 [ISSUE_CLOSURE];GEO-1202@1.9 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1403.md) | [plano](../../08-delivery/test-plans/GEO-1403.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-6-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-6-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-6-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-6-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-6-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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

O sprint possui revisão documental revalidada (`PASS_DOCUMENTAL_REVALIDATED`), mas não está concluído. O status operacional permanece condicionado à execução, às evidências por `criterion_id` e ao encerramento correto das ocorrências multi-sprint.

## Emenda Owner — runner de benchmark

GEO-2702@1.11 fornece o runner real mínimo para executar backends comparáveis, persistir outputs e registrar métricas para o relatório no harness de GEO-1403@2.6. Os adapters e o fluxo Replace não fornecem esse runner; não há cobertura transitiva equivalente.

Prerequisite: GEO-2702@1.11 [ISSUE_CLOSURE], NORMATIVE, native-projectable=YES.
