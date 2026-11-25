# Revisão Sprint por Sprint — 1.9 — Kimi Planner, máscara e Qwen Image Edit via AI Router

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.5;1.7;1.8;A0.3`
- **Ocorrências de issue:** `8`; issues únicas: `8`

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
| API | 0 | 0 | 0 | 0 | 8 |
| Banco | 1 | 0 | 0 | 0 | 7 |
| Frontend | 1 | 0 | 0 | 2 | 5 |
| Geo | 3 | 0 | 0 | 2 | 3 |
| IA | 8 | 0 | 0 | 0 | 0 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0801@1.9` | [GEO-0801](../../08-delivery/issues/GEO-0801.md) — SegmentationService — integração antecipada | `ENABLING_SLICE` | GEO-0703@1.7 [CONTRACT_GATE_NO_FULL_CLOSURE];GEO-0105@1.1 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0801.md) | [plano](../../08-delivery/test-plans/GEO-0801.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1001@1.9` | [GEO-1001](../../08-delivery/issues/GEO-1001.md) — Implementar EditRouter | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-1001.md) | [plano](../../08-delivery/test-plans/GEO-1001.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1002@1.9` | [GEO-1002](../../08-delivery/issues/GEO-1002.md) — Matriz operação × backend | `IMPLEMENTATION_OWNER` | GEO-1001@1.9 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1002.md) | [plano](../../08-delivery/test-plans/GEO-1002.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1003@1.9` | [GEO-1003](../../08-delivery/issues/GEO-1003.md) — Integrar AI Planner Kimi K3 ao fluxo de edição antes do Qwen Image Edit | `IMPLEMENTATION_OWNER` | GEO-0801@1.9 [OCCURRENCE_EVIDENCE];GEO-1001@1.9 [ISSUE_CLOSURE];GEO-1202@1.9 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1003.md) | [plano](../../08-delivery/test-plans/GEO-1003.md) | YES | `PASS_DOCUMENTAL_PLANNED` |
| `GEO-1004@1.9` | [GEO-1004](../../08-delivery/issues/GEO-1004.md) — Router audit | `IMPLEMENTATION_OWNER` | GEO-1001@1.9 [ISSUE_CLOSURE];GEO-0902@1.8 [CONTRACT_AND_INTEGRATION_GATE] | [plano](../../08-delivery/file-plans/GEO-1004.md) | [plano](../../08-delivery/test-plans/GEO-1004.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1201@1.9` | [GEO-1201](../../08-delivery/issues/GEO-1201.md) — Selecionar versão e licença | `POLICY_OWNER` | GEO-0105@1.1 [ISSUE_CLOSURE];GEO-1007@0.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1201.md) | [plano](../../08-delivery/test-plans/GEO-1201.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1202@1.9` | [GEO-1202](../../08-delivery/issues/GEO-1202.md) — Adapter QwenImageEditBackend | `IMPLEMENTATION_OWNER` | GEO-1201@1.9 [ISSUE_CLOSURE];GEO-1001@1.9 [CONTRACT_AND_INTEGRATION_GATE] | [plano](../../08-delivery/file-plans/GEO-1202.md) | [plano](../../08-delivery/test-plans/GEO-1202.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1203@1.9` | [GEO-1203](../../08-delivery/issues/GEO-1203.md) — Quick Edit | `IMPLEMENTATION_OWNER` | GEO-1202@1.9 [ISSUE_CLOSURE];GEO-0703@1.7 [ISSUE_CLOSURE];GEO-0902@1.8 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1203.md) | [plano](../../08-delivery/test-plans/GEO-1203.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-9-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-9-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-9-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-9-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-9-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
