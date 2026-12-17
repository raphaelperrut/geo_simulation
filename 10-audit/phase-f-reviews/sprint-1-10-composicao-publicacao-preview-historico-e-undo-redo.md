# Revisão Sprint por Sprint — 1.10 — Composição, publicação, preview, histórico e undo/redo

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.6;1.9`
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
| API | 2 | 0 | 0 | 0 | 8 |
| Banco | 5 | 0 | 0 | 0 | 5 |
| Frontend | 5 | 0 | 0 | 1 | 4 |
| Geo | 5 | 0 | 0 | 5 | 0 |
| IA | 0 | 0 | 0 | 0 | 10 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0489@1.10` | [GEO-0489](../../08-delivery/issues/GEO-0489.md) — Cenário | `IMPLEMENTATION_OWNER` | GEO-0204;GEO-0701;GEO-0901;GEO-1603;GEO-1702 | [plano](../../08-delivery/file-plans/GEO-0489.md) | [plano](../../08-delivery/test-plans/GEO-0489.md) | YES | `IMPLEMENTED_PENDING_CI` |
| `GEO-1601@1.10` | [GEO-1601](../../08-delivery/issues/GEO-1601.md) — MaskCompositor | `IMPLEMENTATION_OWNER` | GEO-0505;GEO-0703 | [plano](../../08-delivery/file-plans/GEO-1601.md) | [plano](../../08-delivery/test-plans/GEO-1601.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1603@1.10` | [GEO-1603](../../08-delivery/issues/GEO-1603.md) — Publicar overlay tiles | `IMPLEMENTATION_OWNER` | GEO-0604;GEO-0903 | [plano](../../08-delivery/file-plans/GEO-1603.md) | [plano](../../08-delivery/test-plans/GEO-1603.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1604@1.10` | [GEO-1604](../../08-delivery/issues/GEO-1604.md) — Preview antes de aceitar | `VALIDATION_OWNER` | GEO-1601;GEO-1603 | [plano](../../08-delivery/file-plans/GEO-1604.md) | [plano](../../08-delivery/test-plans/GEO-1604.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1605@1.10` | [GEO-1605](../../08-delivery/issues/GEO-1605.md) — Output image validator | `IMPLEMENTATION_OWNER` | GEO-1601 | [plano](../../08-delivery/file-plans/GEO-1605.md) | [plano](../../08-delivery/test-plans/GEO-1605.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1701@1.10` | [GEO-1701](../../08-delivery/issues/GEO-1701.md) — Pilha de histórico | `IMPLEMENTATION_OWNER` | GEO-0104;GEO-0902 | [plano](../../08-delivery/file-plans/GEO-1701.md) | [plano](../../08-delivery/test-plans/GEO-1701.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1702@1.10` | [GEO-1702](../../08-delivery/issues/GEO-1702.md) — Undo | `IMPLEMENTATION_OWNER` | GEO-1701;GEO-1603;GEO-1604 | [plano](../../08-delivery/file-plans/GEO-1702.md) | [plano](../../08-delivery/test-plans/GEO-1702.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1703@1.10` | [GEO-1703](../../08-delivery/issues/GEO-1703.md) — Redo | `IMPLEMENTATION_OWNER` | GEO-1702 | [plano](../../08-delivery/file-plans/GEO-1703.md) | [plano](../../08-delivery/test-plans/GEO-1703.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1704@1.10` | [GEO-1704](../../08-delivery/issues/GEO-1704.md) — Histórico visual | `IMPLEMENTATION_OWNER` | GEO-1701;GEO-1604 | [plano](../../08-delivery/file-plans/GEO-1704.md) | [plano](../../08-delivery/test-plans/GEO-1704.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2201@1.10` | [GEO-2201](../../08-delivery/issues/GEO-2201.md) — Slider antes/depois | `IMPLEMENTATION_OWNER` | GEO-1604 | [plano](../../08-delivery/file-plans/GEO-2201.md) | [plano](../../08-delivery/test-plans/GEO-2201.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-10-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-10-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-10-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-10-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-10-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
