# Revisão Sprint por Sprint — 2.5 — SDXL + ControlNet para edição guiada por geometria

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `2.1;1.9`
- **Ocorrências de issue:** `4`; issues únicas: `4`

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
| API | 0 | 0 | 0 | 0 | 4 |
| Banco | 1 | 0 | 0 | 0 | 3 |
| Frontend | 1 | 0 | 0 | 1 | 2 |
| Geo | 3 | 0 | 0 | 1 | 0 |
| IA | 2 | 0 | 0 | 1 | 1 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-1301@2.5` | [GEO-1301](../../08-delivery/issues/GEO-1301.md) — Adapter ComfyUI/SDXL | `IMPLEMENTATION_OWNER` | GEO-1001;GEO-1007 | [plano](../../08-delivery/file-plans/GEO-1301.md) | [plano](../../08-delivery/test-plans/GEO-1301.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1302@2.5` | [GEO-1302](../../08-delivery/issues/GEO-1302.md) — Path Guided Edit | `IMPLEMENTATION_OWNER` | GEO-1301;GEO-0702;GEO-0902 | [plano](../../08-delivery/file-plans/GEO-1302.md) | [plano](../../08-delivery/test-plans/GEO-1302.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1303@2.5` | [GEO-1303](../../08-delivery/issues/GEO-1303.md) — Presets técnicos | `IMPLEMENTATION_OWNER` | GEO-0106;GEO-0208 | [plano](../../08-delivery/file-plans/GEO-1303.md) | [plano](../../08-delivery/test-plans/GEO-1303.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-1304@2.5` | [GEO-1304](../../08-delivery/issues/GEO-1304.md) — Validação outside-mask | `IMPLEMENTATION_OWNER` | GEO-1302 | [plano](../../08-delivery/file-plans/GEO-1304.md) | [plano](../../08-delivery/test-plans/GEO-1304.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-5-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-5-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-5-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-5-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-5-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
