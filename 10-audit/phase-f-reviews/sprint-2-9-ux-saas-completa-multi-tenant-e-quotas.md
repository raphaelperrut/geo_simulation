# Revisão Sprint por Sprint — 2.9 — UX SaaS completa, multi-tenant e quotas

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.12;2.2`
- **Ocorrências de issue:** `10`; issues únicas: `10`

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
| API | 2 | 1 | 0 | 1 | 6 |
| Banco | 4 | 0 | 0 | 3 | 3 |
| Frontend | 10 | 0 | 0 | 0 | 0 |
| Geo | 1 | 0 | 0 | 2 | 7 |
| IA | 2 | 1 | 0 | 2 | 5 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2401@2.9` | [GEO-2401](../../08-delivery/issues/GEO-2401.md) — Onboarding | `IMPLEMENTATION_OWNER` | GEO-0301@1.3 [ISSUE_CLOSURE];GEO-2502@2.9 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2401.md) | [plano](../../08-delivery/test-plans/GEO-2401.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2402@2.9` | [GEO-2402](../../08-delivery/issues/GEO-2402.md) — Painel simplificado | `IMPLEMENTATION_OWNER` | GEO-0301@1.3 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2402.md) | [plano](../../08-delivery/test-plans/GEO-2402.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2403@2.9` | [GEO-2403](../../08-delivery/issues/GEO-2403.md) — Prompt assistant local | `IMPLEMENTATION_OWNER` | GEO-0107@2.2 [ISSUE_CLOSURE];GEO-2406@2.2 [OCCURRENCE_EVIDENCE] | [plano](../../08-delivery/file-plans/GEO-2403.md) | [plano](../../08-delivery/test-plans/GEO-2403.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2404@2.9` | [GEO-2404](../../08-delivery/issues/GEO-2404.md) — Variações e escolha | `IMPLEMENTATION_OWNER` | GEO-1203@1.9 [ISSUE_CLOSURE];GEO-1604@1.10 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2404.md) | [plano](../../08-delivery/test-plans/GEO-2404.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2405@2.9` | [GEO-2405](../../08-delivery/issues/GEO-2405.md) — Erros amigáveis | `IMPLEMENTATION_OWNER` | GEO-2606@1.11 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2405.md) | [plano](../../08-delivery/test-plans/GEO-2405.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2406@2.9` | [GEO-2406](../../08-delivery/issues/GEO-2406.md) — Biblioteca de prompts | `FRONTEND_EXTENSION` | GEO-0107@2.2 [ISSUE_CLOSURE];GEO-0208@2.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2406.md) | [plano](../../08-delivery/test-plans/GEO-2406.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2407@2.9` | [GEO-2407](../../08-delivery/issues/GEO-2407.md) — Painel de referências | `IMPLEMENTATION_OWNER` | GEO-0707@2.1 [ISSUE_CLOSURE];GEO-0903@1.8 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2407.md) | [plano](../../08-delivery/test-plans/GEO-2407.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2408@2.9` | [GEO-2408](../../08-delivery/issues/GEO-2408.md) — Microinterações de geração | `IMPLEMENTATION_OWNER` | GEO-0904@1.8 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2408.md) | [plano](../../08-delivery/test-plans/GEO-2408.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2502@2.9` | [GEO-2502](../../08-delivery/issues/GEO-2502.md) — Organizações e permissões | `IMPLEMENTATION_OWNER` | GEO-0202@1.2 [ISSUE_CLOSURE];FOUND-0015@A0.2 [ISSUE_CLOSURE];FOUND-0016@A0.2 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-2502.md) | [plano](../../08-delivery/test-plans/GEO-2502.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2503@2.9` | [GEO-2503](../../08-delivery/issues/GEO-2503.md) — Quotas | `IMPLEMENTATION_OWNER` | GEO-2502@2.9 [ISSUE_CLOSURE];GEO-0902@1.8 [CONTRACT_AND_INTEGRATION_GATE] | [plano](../../08-delivery/file-plans/GEO-2503.md) | [plano](../../08-delivery/test-plans/GEO-2503.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-9-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-9-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-9-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-9-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-9-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
