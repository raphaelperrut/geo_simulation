# Revisão Sprint por Sprint — 3.5 — Produção, disaster recovery, suporte e cliente GIS opcional

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.11;3.4`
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
| API | 0 | 1 | 0 | 3 | 1 |
| Banco | 1 | 0 | 0 | 3 | 1 |
| Frontend | 0 | 0 | 0 | 2 | 3 |
| Geo | 0 | 0 | 1 | 4 | 0 |
| IA | 0 | 0 | 0 | 2 | 3 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-3301@3.5` | [GEO-3301](../../08-delivery/issues/GEO-3301.md) — Deploy produção | `IMPLEMENTATION_OWNER` | GEO-3201;GEO-3202;GEO-3203;GEO-3204;GEO-3205;GEO-3206 | [plano](../../08-delivery/file-plans/GEO-3301.md) | [plano](../../08-delivery/test-plans/GEO-3301.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3302@3.5` | [GEO-3302](../../08-delivery/issues/GEO-3302.md) — Backup e disaster recovery | `IMPLEMENTATION_OWNER` | GEO-3301 | [plano](../../08-delivery/file-plans/GEO-3302.md) | [plano](../../08-delivery/test-plans/GEO-3302.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3303@3.5` | [GEO-3303](../../08-delivery/issues/GEO-3303.md) — Monitoramento produção | `IMPLEMENTATION_OWNER` | GEO-3301 | [plano](../../08-delivery/file-plans/GEO-3303.md) | [plano](../../08-delivery/test-plans/GEO-3303.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3304@3.5` | [GEO-3304](../../08-delivery/issues/GEO-3304.md) — Plano de suporte | `IMPLEMENTATION_OWNER` | GEO-3302;GEO-3303;GEO-2605 | [plano](../../08-delivery/file-plans/GEO-3304.md) | [plano](../../08-delivery/test-plans/GEO-3304.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3305@3.5` | [GEO-3305](../../08-delivery/issues/GEO-3305.md) — Cliente GIS opcional como consumidor da API | `IMPLEMENTATION_OWNER` | GEO-3301;GEO-0207;GEO-2302;GEO-1903 | [plano](../../08-delivery/file-plans/GEO-3305.md) | [plano](../../08-delivery/test-plans/GEO-3305.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-3-5-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-3-5-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-3-5-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-3-5-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-3-5-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
