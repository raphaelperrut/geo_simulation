# Revisão Sprint por Sprint — 2.11 — Performance operacional, registros avançados e Release Candidate

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.3;2.4;2.5;2.7;2.8;2.9;2.10`
- **Ocorrências de issue:** `11`; issues únicas: `11`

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
| API | 2 | 0 | 6 | 0 | 3 |
| Banco | 2 | 0 | 4 | 0 | 5 |
| Frontend | 1 | 0 | 6 | 4 | 0 |
| Geo | 4 | 0 | 6 | 1 | 0 |
| IA | 1 | 0 | 5 | 0 | 5 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2902@2.11` | [GEO-2902](../../08-delivery/issues/GEO-2902.md) — Otimizar overlay tiling | `RC_BASELINE` | GEO-0604;GEO-1603 | [plano](../../08-delivery/file-plans/GEO-2902.md) | [plano](../../08-delivery/test-plans/GEO-2902.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2903@2.11` | [GEO-2903](../../08-delivery/issues/GEO-2903.md) — Otimizar fila GPU | `RC_BASELINE` | GEO-0901;GEO-1007 | [plano](../../08-delivery/file-plans/GEO-2903.md) | [plano](../../08-delivery/test-plans/GEO-2903.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2905@2.11` | [GEO-2905](../../08-delivery/issues/GEO-2905.md) — Registro local de arquivo grande | `RC_BASELINE` | GEO-0205;GEO-0502 | [plano](../../08-delivery/file-plans/GEO-2905.md) | [plano](../../08-delivery/test-plans/GEO-2905.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2906@2.11` | [GEO-2906](../../08-delivery/issues/GEO-2906.md) — Registro operacional WMS/XYZ | `RC_BASELINE` | GEO-0205;GEO-0304 | [plano](../../08-delivery/file-plans/GEO-2906.md) | [plano](../../08-delivery/test-plans/GEO-2906.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2907@2.11` | [GEO-2907](../../08-delivery/issues/GEO-2907.md) — Tiling com overlap e mosaicagem | `RC_BASELINE` | GEO-0601;GEO-0602;GEO-2901;GEO-2902 | [plano](../../08-delivery/file-plans/GEO-2907.md) | [plano](../../08-delivery/test-plans/GEO-2907.md) | NO | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3201@2.11` | [GEO-3201](../../08-delivery/issues/GEO-3201.md) — E2E sobre mosaico local | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3201.md) | [plano](../../08-delivery/test-plans/GEO-3201.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3202@2.11` | [GEO-3202](../../08-delivery/issues/GEO-3202.md) — E2E sobre WMS/WMTS/XYZ custom | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3202.md) | [plano](../../08-delivery/test-plans/GEO-3202.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3203@2.11` | [GEO-3203](../../08-delivery/issues/GEO-3203.md) — E2E sobre Google Satellite | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3203.md) | [plano](../../08-delivery/test-plans/GEO-3203.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3204@2.11` | [GEO-3204](../../08-delivery/issues/GEO-3204.md) — E2E múltiplos backends | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3204.md) | [plano](../../08-delivery/test-plans/GEO-3204.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3205@2.11` | [GEO-3205](../../08-delivery/issues/GEO-3205.md) — E2E análise | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3205.md) | [plano](../../08-delivery/test-plans/GEO-3205.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3206@2.11` | [GEO-3206](../../08-delivery/issues/GEO-3206.md) — E2E exportação e auditoria | `VALIDATION_OWNER` | GEO-2704 | [plano](../../08-delivery/file-plans/GEO-3206.md) | [plano](../../08-delivery/test-plans/GEO-3206.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-11-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-11-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-11-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-11-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-11-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
