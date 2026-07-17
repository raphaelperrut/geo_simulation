# Revisão Sprint por Sprint — 1.6 — Tile service e overlay georreferenciado reversível

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.3;1.5`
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
| API | 1 | 0 | 0 | 0 | 4 |
| Banco | 0 | 0 | 0 | 0 | 5 |
| Frontend | 1 | 0 | 0 | 2 | 2 |
| Geo | 5 | 0 | 0 | 0 | 0 |
| IA | 0 | 0 | 0 | 0 | 5 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0601@1.6` | [GEO-0601](../../08-delivery/issues/GEO-0601.md) — Criar TileAddress e TilePyramid | `IMPLEMENTATION_OWNER` | GEO-0503 | [plano](../../08-delivery/file-plans/GEO-0601.md) | [plano](../../08-delivery/test-plans/GEO-0601.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0602@1.6` | [GEO-0602](../../08-delivery/issues/GEO-0602.md) — Extrair patch de fontes tileadas | `IMPLEMENTATION_OWNER` | GEO-0601;GEO-0502 | [plano](../../08-delivery/file-plans/GEO-0602.md) | [plano](../../08-delivery/test-plans/GEO-0602.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0603@1.6` | [GEO-0603](../../08-delivery/issues/GEO-0603.md) — Gerar overlay com alpha | `IMPLEMENTATION_OWNER` | GEO-0505 | [plano](../../08-delivery/file-plans/GEO-0603.md) | [plano](../../08-delivery/test-plans/GEO-0603.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0604@1.6` | [GEO-0604](../../08-delivery/issues/GEO-0604.md) — Cortar overlay em tiles XYZ | `IMPLEMENTATION_OWNER` | GEO-0601;GEO-0603;GEO-0201 | [plano](../../08-delivery/file-plans/GEO-0604.md) | [plano](../../08-delivery/test-plans/GEO-0604.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0605@1.6` | [GEO-0605](../../08-delivery/issues/GEO-0605.md) — Renderizar overlay no mapa | `IMPLEMENTATION_OWNER` | GEO-0302;GEO-0604 | [plano](../../08-delivery/file-plans/GEO-0605.md) | [plano](../../08-delivery/test-plans/GEO-0605.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-6-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-6-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-6-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-6-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-6-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
