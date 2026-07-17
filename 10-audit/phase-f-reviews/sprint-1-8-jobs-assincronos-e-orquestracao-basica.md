# Revisão Sprint por Sprint — 1.8 — Jobs assíncronos e orquestração básica

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.2;A0.2`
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
| API | 2 | 0 | 0 | 2 | 0 |
| Banco | 2 | 0 | 0 | 1 | 1 |
| Frontend | 1 | 0 | 0 | 2 | 1 |
| Geo | 0 | 0 | 0 | 1 | 3 |
| IA | 0 | 0 | 0 | 1 | 3 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0901@1.8` | [GEO-0901](../../08-delivery/issues/GEO-0901.md) — Configurar Redis + worker | `IMPLEMENTATION_OWNER` | GEO-0201;FOUND-0019;FOUND-0020 | [plano](../../08-delivery/file-plans/GEO-0901.md) | [plano](../../08-delivery/test-plans/GEO-0901.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0902@1.8` | [GEO-0902](../../08-delivery/issues/GEO-0902.md) — Lifecycle de EditJob | `IMPLEMENTATION_OWNER` | GEO-0901;GEO-0104 | [plano](../../08-delivery/file-plans/GEO-0902.md) | [plano](../../08-delivery/test-plans/GEO-0902.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0903@1.8` | [GEO-0903](../../08-delivery/issues/GEO-0903.md) — Persistir artefatos de job | `IMPLEMENTATION_OWNER` | GEO-0902;GEO-0206 | [plano](../../08-delivery/file-plans/GEO-0903.md) | [plano](../../08-delivery/test-plans/GEO-0903.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0904@1.8` | [GEO-0904](../../08-delivery/issues/GEO-0904.md) — Progresso em tempo real | `IMPLEMENTATION_OWNER` | GEO-0902;GEO-0301 | [plano](../../08-delivery/file-plans/GEO-0904.md) | [plano](../../08-delivery/test-plans/GEO-0904.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-8-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-8-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-8-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-8-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-8-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
