# Revisão Sprint por Sprint — 2.2 — Edit Case Registry e Template Compiler

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.12;A0.3`
- **Ocorrências de issue:** `12`; issues únicas: `12`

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
| API | 1 | 0 | 0 | 0 | 11 |
| Banco | 5 | 2 | 0 | 1 | 4 |
| Frontend | 3 | 0 | 0 | 4 | 5 |
| Geo | 1 | 1 | 1 | 3 | 6 |
| IA | 2 | 6 | 1 | 0 | 3 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0106@2.2` | [GEO-0106](../../08-delivery/issues/GEO-0106.md) — Modelar EditCaseTemplate e CaseRegistry | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-0106.md) | [plano](../../08-delivery/test-plans/GEO-0106.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0107@2.2` | [GEO-0107](../../08-delivery/issues/GEO-0107.md) — Contrato PromptBundle | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-0107.md) | [plano](../../08-delivery/test-plans/GEO-0107.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0208@2.2` | [GEO-0208](../../08-delivery/issues/GEO-0208.md) — Persistência do Edit Case Registry | `IMPLEMENTATION_OWNER` | GEO-0203@1.2 [ISSUE_CLOSURE];GEO-0106@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0208.md) | [plano](../../08-delivery/test-plans/GEO-0208.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0209@2.2` | [GEO-0209](../../08-delivery/issues/GEO-0209.md) — Endpoint de compilação de template | `IMPLEMENTATION_OWNER` | GEO-0201@1.2 [ISSUE_CLOSURE];GEO-0106@2.2 [ISSUE_CLOSURE];GEO-0107@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-0209.md) | [plano](../../08-delivery/test-plans/GEO-0209.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1005@2.2` | [GEO-1005](../../08-delivery/issues/GEO-1005.md) — Roteamento com hints de template | `IMPLEMENTATION_OWNER` | GEO-1001@1.9 [CONTRACT_AND_EVIDENCE_GATE];GEO-0106@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1005.md) | [plano](../../08-delivery/test-plans/GEO-1005.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1006@2.2` | [GEO-1006](../../08-delivery/issues/GEO-1006.md) — Roteamento dirigido por template | `IMPLEMENTATION_OWNER` | GEO-1005@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE];GEO-0209@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1006.md) | [plano](../../08-delivery/test-plans/GEO-1006.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1607@2.2` | [GEO-1607](../../08-delivery/issues/GEO-1607.md) — Quality gates por template | `IMPLEMENTATION_OWNER` | GEO-0106@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE];GEO-1605@1.10 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-1607.md) | [plano](../../08-delivery/test-plans/GEO-1607.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2406@2.2` | [GEO-2406](../../08-delivery/issues/GEO-2406.md) — Biblioteca de prompts | `BACKEND_OWNER` | GEO-0107@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2406.md) | [plano](../../08-delivery/test-plans/GEO-2406.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2409@2.2` | [GEO-2409](../../08-delivery/issues/GEO-2409.md) — Wizard de criação de caso de uso | `IMPLEMENTATION_OWNER` | GEO-0106@2.2 [ISSUE_CLOSURE];GEO-0107@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE];GEO-0209@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2409.md) | [plano](../../08-delivery/test-plans/GEO-2409.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2410@2.2` | [GEO-2410](../../08-delivery/issues/GEO-2410.md) — Galeria de casos de uso | `IMPLEMENTATION_OWNER` | GEO-0208@2.2 [ISSUE_CLOSURE];GEO-2409@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2410.md) | [plano](../../08-delivery/test-plans/GEO-2410.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2707@2.2` | [GEO-2707](../../08-delivery/issues/GEO-2707.md) — Harness por template de caso de uso | `VALIDATION_OWNER` | GEO-0106@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE];GEO-2702@1.11 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2707.md) | [plano](../../08-delivery/test-plans/GEO-2707.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2805@2.2` | [GEO-2805](../../08-delivery/issues/GEO-2805.md) — Governança de templates sensíveis | `POLICY_OWNER` | GEO-1607@2.2 [ISSUE_CLOSURE];GEO-2803@1.4 [ISSUE_CLOSURE];GEO-2804@1.4 [ISSUE_CLOSURE];GEO-2304@1.11 [OCCURRENCE_EVIDENCE] | [plano](../../08-delivery/file-plans/GEO-2805.md) | [plano](../../08-delivery/test-plans/GEO-2805.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-2-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-2-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-2-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-2-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-2-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
