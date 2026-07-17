# Revisão Sprint por Sprint — 2.10 — Observabilidade, diagnóstico, harness e governança operacional

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.8;2.9`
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
| API | 1 | 0 | 1 | 4 | 2 |
| Banco | 0 | 1 | 1 | 1 | 5 |
| Frontend | 2 | 0 | 1 | 3 | 2 |
| Geo | 0 | 0 | 1 | 5 | 2 |
| IA | 0 | 0 | 1 | 5 | 2 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2602@2.10` | [GEO-2602](../../08-delivery/issues/GEO-2602.md) — Métricas | `IMPLEMENTATION_OWNER` | GEO-2601 | [plano](../../08-delivery/file-plans/GEO-2602.md) | [plano](../../08-delivery/test-plans/GEO-2602.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2603@2.10` | [GEO-2603](../../08-delivery/issues/GEO-2603.md) — Tracing | `IMPLEMENTATION_OWNER` | GEO-2601;GEO-2602 | [plano](../../08-delivery/file-plans/GEO-2603.md) | [plano](../../08-delivery/test-plans/GEO-2603.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2604@2.10` | [GEO-2604](../../08-delivery/issues/GEO-2604.md) — Dashboard operacional | `IMPLEMENTATION_OWNER` | GEO-2602;GEO-2603 | [plano](../../08-delivery/file-plans/GEO-2604.md) | [plano](../../08-delivery/test-plans/GEO-2604.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2605@2.10` | [GEO-2605](../../08-delivery/issues/GEO-2605.md) — Pacote de diagnóstico por job | `IMPLEMENTATION_OWNER` | GEO-2601;GEO-0903 | [plano](../../08-delivery/file-plans/GEO-2605.md) | [plano](../../08-delivery/test-plans/GEO-2605.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2704@2.10` | [GEO-2704](../../08-delivery/issues/GEO-2704.md) — Release gate | `IMPLEMENTATION_OWNER` | GEO-2703;GEO-3105 | [plano](../../08-delivery/file-plans/GEO-2704.md) | [plano](../../08-delivery/test-plans/GEO-2704.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2706@2.10` | [GEO-2706](../../08-delivery/issues/GEO-2706.md) — Harness de vetorização por cor | `VALIDATION_OWNER` | GEO-1904 | [plano](../../08-delivery/file-plans/GEO-2706.md) | [plano](../../08-delivery/test-plans/GEO-2706.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2802@2.10` | [GEO-2802](../../08-delivery/issues/GEO-2802.md) — Bloqueios de exportação | `POLICY_OWNER` | GEO-2801;GEO-0403;GEO-2301;GEO-2302;GEO-2303 | [plano](../../08-delivery/file-plans/GEO-2802.md) | [plano](../../08-delivery/test-plans/GEO-2802.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3105@2.10` | [GEO-3105](../../08-delivery/issues/GEO-3105.md) — Bloqueio de mocks em produção | `IMPLEMENTATION_OWNER` | GEO-3103 | [plano](../../08-delivery/file-plans/GEO-3105.md) | [plano](../../08-delivery/test-plans/GEO-3105.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-10-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-10-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-10-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-10-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-10-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
