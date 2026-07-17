# Revisão Sprint por Sprint — 2.3 — SAM 3 e SAMGeo para seleção inteligente

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.7;1.8;A0.3`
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
| API | 0 | 0 | 0 | 0 | 5 |
| Banco | 0 | 0 | 0 | 0 | 5 |
| Frontend | 0 | 0 | 0 | 1 | 4 |
| Geo | 5 | 0 | 0 | 0 | 0 |
| IA | 5 | 0 | 0 | 0 | 0 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0801@2.3` | [GEO-0801](../../08-delivery/issues/GEO-0801.md) — SegmentationService | `IMPLEMENTATION_OWNER` | GEO-0703;GEO-0105 | [plano](../../08-delivery/file-plans/GEO-0801.md) | [plano](../../08-delivery/test-plans/GEO-0801.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0802@2.3` | [GEO-0802](../../08-delivery/issues/GEO-0802.md) — SAM 3 por ponto/box | `IMPLEMENTATION_OWNER` | GEO-0801 | [plano](../../08-delivery/file-plans/GEO-0802.md) | [plano](../../08-delivery/test-plans/GEO-0802.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0803@2.3` | [GEO-0803](../../08-delivery/issues/GEO-0803.md) — SAM 3 por texto/conceito | `IMPLEMENTATION_OWNER` | GEO-0801 | [plano](../../08-delivery/file-plans/GEO-0803.md) | [plano](../../08-delivery/test-plans/GEO-0803.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0804@2.3` | [GEO-0804](../../08-delivery/issues/GEO-0804.md) — SAM 3 por exemplar | `IMPLEMENTATION_OWNER` | GEO-0801 | [plano](../../08-delivery/file-plans/GEO-0804.md) | [plano](../../08-delivery/test-plans/GEO-0804.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0805@2.3` | [GEO-0805](../../08-delivery/issues/GEO-0805.md) — SAMGeo | `IMPLEMENTATION_OWNER` | GEO-0801 | [plano](../../08-delivery/file-plans/GEO-0805.md) | [plano](../../08-delivery/test-plans/GEO-0805.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-3-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-3-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-3-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-3-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-3-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
