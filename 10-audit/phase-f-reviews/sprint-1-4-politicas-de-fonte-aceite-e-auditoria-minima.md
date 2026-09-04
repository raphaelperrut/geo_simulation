# Revisão Sprint por Sprint — 1.4 — Políticas de fonte, aceite e auditoria mínima

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.2;1.3`
- **Ocorrências de issue:** `7`; issues únicas: `7`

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
| API | 1 | 0 | 0 | 0 | 6 |
| Banco | 4 | 1 | 0 | 1 | 1 |
| Frontend | 2 | 0 | 0 | 3 | 2 |
| Geo | 0 | 2 | 0 | 2 | 3 |
| IA | 0 | 1 | 0 | 0 | 6 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0401@1.4` | [GEO-0401](../../08-delivery/issues/GEO-0401.md) — Modal de responsabilidade | `IMPLEMENTATION_OWNER` | GEO-0301@1.3 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0401.md) | [plano](../../08-delivery/test-plans/GEO-0401.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0402@1.4` | [GEO-0402](../../08-delivery/issues/GEO-0402.md) — Persistir LicenseAttestation | `IMPLEMENTATION_OWNER` | GEO-0103@1.1 [ISSUE_CLOSURE];GEO-0203@1.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0402.md) | [plano](../../08-delivery/test-plans/GEO-0402.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0403@1.4` | [GEO-0403](../../08-delivery/issues/GEO-0403.md) — Bloqueio server-side | `IMPLEMENTATION_OWNER` | GEO-0402@1.4 [ISSUE_CLOSURE];GEO-0205@1.2 [ISSUE_CLOSURE];GEO-0201@1.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0403.md) | [plano](../../08-delivery/test-plans/GEO-0403.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0404@1.4` | [GEO-0404](../../08-delivery/issues/GEO-0404.md) — Audit log de fonte externa | `IMPLEMENTATION_OWNER` | GEO-0402@1.4 [ISSUE_CLOSURE];GEO-0203@1.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0404.md) | [plano](../../08-delivery/test-plans/GEO-0404.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2801@1.4` | [GEO-2801](../../08-delivery/issues/GEO-2801.md) — Revisar políticas por fonte | `POLICY_OWNER` | GEO-0102@1.1 [ISSUE_CLOSURE];GEO-0404@1.4 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2801.md) | [plano](../../08-delivery/test-plans/GEO-2801.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2803@1.4` | [GEO-2803](../../08-delivery/issues/GEO-2803.md) — Metadados de simulação | `POLICY_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-2803.md) | [plano](../../08-delivery/test-plans/GEO-2803.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2804@1.4` | [GEO-2804](../../08-delivery/issues/GEO-2804.md) — Termos internos | `POLICY_OWNER` | GEO-0401@1.4 [ISSUE_CLOSURE];GEO-0402@1.4 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2804.md) | [plano](../../08-delivery/test-plans/GEO-2804.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-4-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-4-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-4-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-4-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-4-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
