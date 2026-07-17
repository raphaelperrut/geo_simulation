# Revisão Sprint por Sprint — 1.5 — GeoRaster Core: leitura, patch e validação geoespacial

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.1;1.2`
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
| API | 0 | 0 | 0 | 0 | 8 |
| Banco | 0 | 0 | 0 | 0 | 8 |
| Frontend | 0 | 0 | 0 | 0 | 8 |
| Geo | 8 | 0 | 0 | 0 | 0 |
| IA | 0 | 0 | 0 | 0 | 8 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0501@1.5` | [GEO-0501](../../08-delivery/issues/GEO-0501.md) — Leitura de GeoTIFF | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0501.md) | [plano](../../08-delivery/test-plans/GEO-0501.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0502@1.5` | [GEO-0502](../../08-delivery/issues/GEO-0502.md) — Leitura de COG por janela | `IMPLEMENTATION_OWNER` | GEO-0501 | [plano](../../08-delivery/file-plans/GEO-0502.md) | [plano](../../08-delivery/test-plans/GEO-0502.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0503@1.5` | [GEO-0503](../../08-delivery/issues/GEO-0503.md) — Conversão pixel ↔ coordenada | `IMPLEMENTATION_OWNER` | GEO-0501 | [plano](../../08-delivery/file-plans/GEO-0503.md) | [plano](../../08-delivery/test-plans/GEO-0503.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0504@1.5` | [GEO-0504](../../08-delivery/issues/GEO-0504.md) — Extração de patch com contexto | `IMPLEMENTATION_OWNER` | GEO-0502;GEO-0503 | [plano](../../08-delivery/file-plans/GEO-0504.md) | [plano](../../08-delivery/test-plans/GEO-0504.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0505@1.5` | [GEO-0505](../../08-delivery/issues/GEO-0505.md) — Escrita de GeoTIFF composto | `IMPLEMENTATION_OWNER` | GEO-0501;GEO-0503 | [plano](../../08-delivery/file-plans/GEO-0505.md) | [plano](../../08-delivery/test-plans/GEO-0505.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0506@1.5` | [GEO-0506](../../08-delivery/issues/GEO-0506.md) — CaptureValidator geoespacial | `IMPLEMENTATION_OWNER` | GEO-0503;GEO-0504 | [plano](../../08-delivery/file-plans/GEO-0506.md) | [plano](../../08-delivery/test-plans/GEO-0506.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0507@1.5` | [GEO-0507](../../08-delivery/issues/GEO-0507.md) — Estimativa de resolução nativa | `IMPLEMENTATION_OWNER` | GEO-0501 | [plano](../../08-delivery/file-plans/GEO-0507.md) | [plano](../../08-delivery/test-plans/GEO-0507.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0508@1.5` | [GEO-0508](../../08-delivery/issues/GEO-0508.md) — Pixel budget e tamanho adaptativo de patch | `IMPLEMENTATION_OWNER` | GEO-0504;GEO-0507 | [plano](../../08-delivery/file-plans/GEO-0508.md) | [plano](../../08-delivery/test-plans/GEO-0508.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-5-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-5-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-5-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-5-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-5-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
