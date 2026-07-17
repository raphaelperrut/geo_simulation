# Revisão Sprint por Sprint — 3.4 — Escala, tiling avançado, overlap e mosaicagem

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.11`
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
| API | 3 | 0 | 0 | 0 | 4 |
| Banco | 2 | 0 | 0 | 1 | 4 |
| Frontend | 2 | 0 | 0 | 5 | 0 |
| Geo | 6 | 0 | 0 | 1 | 0 |
| IA | 1 | 0 | 0 | 1 | 5 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-2901@3.4` | [GEO-2901](../../08-delivery/issues/GEO-2901.md) — Otimizar extração de patches | `IMPLEMENTATION_OWNER` | GEO-0504;GEO-0508 | [plano](../../08-delivery/file-plans/GEO-2901.md) | [plano](../../08-delivery/test-plans/GEO-2901.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2902@3.4` | [GEO-2902](../../08-delivery/issues/GEO-2902.md) — Otimizar overlay tiling | `SCALE_EXTENSION` | GEO-0604;GEO-1603 | [plano](../../08-delivery/file-plans/GEO-2902.md) | [plano](../../08-delivery/test-plans/GEO-2902.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2903@3.4` | [GEO-2903](../../08-delivery/issues/GEO-2903.md) — Otimizar fila GPU | `SCALE_EXTENSION` | GEO-0901;GEO-1007 | [plano](../../08-delivery/file-plans/GEO-2903.md) | [plano](../../08-delivery/test-plans/GEO-2903.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2904@3.4` | [GEO-2904](../../08-delivery/issues/GEO-2904.md) — Limitar ROI grande | `IMPLEMENTATION_OWNER` | GEO-0508;GEO-0902 | [plano](../../08-delivery/file-plans/GEO-2904.md) | [plano](../../08-delivery/test-plans/GEO-2904.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2905@3.4` | [GEO-2905](../../08-delivery/issues/GEO-2905.md) — Registro local de arquivo grande | `SCALE_EXTENSION` | GEO-0205;GEO-0502 | [plano](../../08-delivery/file-plans/GEO-2905.md) | [plano](../../08-delivery/test-plans/GEO-2905.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2906@3.4` | [GEO-2906](../../08-delivery/issues/GEO-2906.md) — Registro operacional WMS/XYZ | `SCALE_EXTENSION` | GEO-0205;GEO-0304 | [plano](../../08-delivery/file-plans/GEO-2906.md) | [plano](../../08-delivery/test-plans/GEO-2906.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2907@3.4` | [GEO-2907](../../08-delivery/issues/GEO-2907.md) — Tiling com overlap e mosaicagem | `SCALE_EXTENSION` | GEO-0601;GEO-0602;GEO-2901;GEO-2902 | [plano](../../08-delivery/file-plans/GEO-2907.md) | [plano](../../08-delivery/test-plans/GEO-2907.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-3-4-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-3-4-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-3-4-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-3-4-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-3-4-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
