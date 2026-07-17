# Revisão Sprint por Sprint — 0.3 — Fundação, arquitetura, contexto e documentação estrutural a ser seguida

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `0.2`
- **Ocorrências de issue:** `3`; issues únicas: `3`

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
| API | 0 | 1 | 0 | 0 | 2 |
| Banco | 0 | 0 | 0 | 0 | 3 |
| Frontend | 0 | 1 | 0 | 0 | 2 |
| Geo | 0 | 0 | 0 | 0 | 3 |
| IA | 0 | 0 | 0 | 0 | 3 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0002@0.3` | [GEO-0002](../../08-delivery/issues/GEO-0002.md) — Documentar DDD e bounded contexts | `IMPLEMENTATION_OWNER` | GEO-0001 | [plano](../../08-delivery/file-plans/GEO-0002.md) | [plano](../../08-delivery/test-plans/GEO-0002.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0003@0.3` | [GEO-0003](../../08-delivery/issues/GEO-0003.md) — Criar ADRs iniciais | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0003.md) | [plano](../../08-delivery/test-plans/GEO-0003.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0005@0.3` | [GEO-0005](../../08-delivery/issues/GEO-0005.md) — ADR API-first e clientes | `CONFORMANCE_REVIEW` | GEO-0003 | [plano](../../08-delivery/file-plans/GEO-0005.md) | [plano](../../08-delivery/test-plans/GEO-0005.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-0-3-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-0-3-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-0-3-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-0-3-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-0-3-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
