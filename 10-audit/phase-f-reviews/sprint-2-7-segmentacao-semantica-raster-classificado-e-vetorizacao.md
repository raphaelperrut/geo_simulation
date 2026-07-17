# Revisão Sprint por Sprint — 2.7 — Segmentação semântica, raster classificado e vetorização

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.3;1.11`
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
| API | 0 | 0 | 0 | 0 | 7 |
| Banco | 0 | 0 | 0 | 0 | 7 |
| Frontend | 3 | 0 | 0 | 4 | 0 |
| Geo | 7 | 0 | 0 | 0 | 0 |
| IA | 1 | 0 | 0 | 0 | 6 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-1801@2.7` | [GEO-1801](../../08-delivery/issues/GEO-1801.md) — Modelo semântico inicial | `IMPLEMENTATION_OWNER` | GEO-0801;GEO-2701 | [plano](../../08-delivery/file-plans/GEO-1801.md) | [plano](../../08-delivery/test-plans/GEO-1801.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1802@2.7` | [GEO-1802](../../08-delivery/issues/GEO-1802.md) — Raster classificado | `IMPLEMENTATION_OWNER` | GEO-1801 | [plano](../../08-delivery/file-plans/GEO-1802.md) | [plano](../../08-delivery/test-plans/GEO-1802.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1803@2.7` | [GEO-1803](../../08-delivery/issues/GEO-1803.md) — Correção manual da classificação | `IMPLEMENTATION_OWNER` | GEO-1802;GEO-0703 | [plano](../../08-delivery/file-plans/GEO-1803.md) | [plano](../../08-delivery/test-plans/GEO-1803.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1901@2.7` | [GEO-1901](../../08-delivery/issues/GEO-1901.md) — Polygonize | `IMPLEMENTATION_OWNER` | GEO-1802 | [plano](../../08-delivery/file-plans/GEO-1901.md) | [plano](../../08-delivery/test-plans/GEO-1901.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1902@2.7` | [GEO-1902](../../08-delivery/issues/GEO-1902.md) — Skeletonize/vetorização linear | `IMPLEMENTATION_OWNER` | GEO-1802 | [plano](../../08-delivery/file-plans/GEO-1902.md) | [plano](../../08-delivery/test-plans/GEO-1902.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1903@2.7` | [GEO-1903](../../08-delivery/issues/GEO-1903.md) — Export vetorial | `IMPLEMENTATION_OWNER` | GEO-1901;GEO-1902 | [plano](../../08-delivery/file-plans/GEO-1903.md) | [plano](../../08-delivery/test-plans/GEO-1903.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1904@2.7` | [GEO-1904](../../08-delivery/issues/GEO-1904.md) — Vetorização por cor com eyedropper | `IMPLEMENTATION_OWNER` | GEO-1802;GEO-1901 | [plano](../../08-delivery/file-plans/GEO-1904.md) | [plano](../../08-delivery/test-plans/GEO-1904.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-7-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-7-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-7-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-7-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-7-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
