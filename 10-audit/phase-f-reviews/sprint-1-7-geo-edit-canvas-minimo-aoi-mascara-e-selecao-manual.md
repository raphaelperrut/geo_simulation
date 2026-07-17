# Revisão Sprint por Sprint — 1.7 — Geo Edit Canvas mínimo: AOI, máscara e seleção manual

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.3;1.5`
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
| Frontend | 2 | 0 | 0 | 1 | 0 |
| Geo | 3 | 0 | 0 | 0 | 0 |
| IA | 0 | 0 | 0 | 0 | 3 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0701@1.7` | [GEO-0701](../../08-delivery/issues/GEO-0701.md) — Brush, polígono e retângulo | `IMPLEMENTATION_OWNER` | GEO-0302 | [plano](../../08-delivery/file-plans/GEO-0701.md) | [plano](../../08-delivery/test-plans/GEO-0701.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0703@1.7` | [GEO-0703](../../08-delivery/issues/GEO-0703.md) — Editor de máscara | `IMPLEMENTATION_OWNER` | GEO-0701 | [plano](../../08-delivery/file-plans/GEO-0703.md) | [plano](../../08-delivery/test-plans/GEO-0703.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0704@1.7` | [GEO-0704](../../08-delivery/issues/GEO-0704.md) — Export temporário de máscara/scribble | `IMPLEMENTATION_OWNER` | GEO-0703;GEO-0505 | [plano](../../08-delivery/file-plans/GEO-0704.md) | [plano](../../08-delivery/test-plans/GEO-0704.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-7-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-7-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-7-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-7-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-7-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
