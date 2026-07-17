# Revisão Sprint por Sprint — 1.3 — Frontend base, mapa e painel de camadas

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.2`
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
| Banco | 0 | 0 | 0 | 1 | 4 |
| Frontend | 5 | 0 | 0 | 0 | 0 |
| Geo | 3 | 0 | 0 | 1 | 1 |
| IA | 0 | 0 | 0 | 0 | 5 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0301@1.3` | [GEO-0301](../../08-delivery/issues/GEO-0301.md) — Criar app web | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0301.md) | [plano](../../08-delivery/test-plans/GEO-0301.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0302@1.3` | [GEO-0302](../../08-delivery/issues/GEO-0302.md) — Integrar mapa | `IMPLEMENTATION_OWNER` | GEO-0301 | [plano](../../08-delivery/file-plans/GEO-0302.md) | [plano](../../08-delivery/test-plans/GEO-0302.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0303@1.3` | [GEO-0303](../../08-delivery/issues/GEO-0303.md) — Adicionar Google Satellite como camada padrão | `IMPLEMENTATION_OWNER` | GEO-0302;GEO-0102 | [plano](../../08-delivery/file-plans/GEO-0303.md) | [plano](../../08-delivery/test-plans/GEO-0303.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0304@1.3` | [GEO-0304](../../08-delivery/issues/GEO-0304.md) — Adicionar WMS/WMTS/XYZ customizado | `IMPLEMENTATION_OWNER` | GEO-0302;GEO-0205 | [plano](../../08-delivery/file-plans/GEO-0304.md) | [plano](../../08-delivery/test-plans/GEO-0304.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0305@1.3` | [GEO-0305](../../08-delivery/issues/GEO-0305.md) — Painel de camadas | `IMPLEMENTATION_OWNER` | GEO-0302 | [plano](../../08-delivery/file-plans/GEO-0305.md) | [plano](../../08-delivery/test-plans/GEO-0305.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-3-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-3-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-3-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-3-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-3-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
