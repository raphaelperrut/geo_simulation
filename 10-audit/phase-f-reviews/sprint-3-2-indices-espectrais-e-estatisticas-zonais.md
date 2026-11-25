# Revisão Sprint por Sprint — 3.2 — Índices espectrais e estatísticas zonais

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.11;1.5`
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
| API | 0 | 0 | 1 | 0 | 4 |
| Banco | 0 | 0 | 0 | 0 | 5 |
| Frontend | 0 | 0 | 1 | 4 | 0 |
| Geo | 4 | 0 | 1 | 0 | 0 |
| IA | 0 | 0 | 1 | 0 | 4 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2001@3.2` | [GEO-2001](../../08-delivery/issues/GEO-2001.md) — Band mapping | `IMPLEMENTATION_OWNER` | GEO-0501@1.5 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2001.md) | [plano](../../08-delivery/test-plans/GEO-2001.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2002@3.2` | [GEO-2002](../../08-delivery/issues/GEO-2002.md) — Calcular índices | `IMPLEMENTATION_OWNER` | GEO-2001@3.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2002.md) | [plano](../../08-delivery/test-plans/GEO-2002.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2003@3.2` | [GEO-2003](../../08-delivery/issues/GEO-2003.md) — Índices RGB aproximados | `IMPLEMENTATION_OWNER` | GEO-2001@3.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2003.md) | [plano](../../08-delivery/test-plans/GEO-2003.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2004@3.2` | [GEO-2004](../../08-delivery/issues/GEO-2004.md) — Estatísticas zonais | `IMPLEMENTATION_OWNER` | GEO-2001@3.2 [ISSUE_CLOSURE];GEO-0703@1.7 [CONTRACT_GATE_NO_FULL_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2004.md) | [plano](../../08-delivery/test-plans/GEO-2004.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3205@3.2` | [GEO-3205](../../08-delivery/issues/GEO-3205.md) — E2E análise | `VALIDATION_OWNER` | GEO-2002@3.2 [ISSUE_CLOSURE];GEO-2704@2.10 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3205.md) | [plano](../../08-delivery/test-plans/GEO-3205.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-3-2-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-3-2-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-3-2-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-3-2-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-3-2-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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

## Satisfação occurrence-aware

Tabela derivada dos bindings da matriz de occurrences; B/F mantém a proveniência nas matrizes. OCCURRENCE_EVIDENCE exige somente a evidence da slice, não closure posterior. ISSUE_CLOSURE exige evidence da autoridade de encerramento. Pares não native-projectable continuam obrigatórios quando aplicáveis. Dependency-unblocked não promove Sprint futuro a Ready.

GEO-3205 executa o E2E somente após GEO-2002@3.2 e band mapping de GEO-2001, preservando os seis critérios canônicos.
