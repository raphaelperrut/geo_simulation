# Revisão Sprint por Sprint — 1.2 — API, persistência e RunRegistry mínimo

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.1`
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
| API | 4 | 1 | 0 | 0 | 2 |
| Banco | 3 | 0 | 0 | 1 | 3 |
| Frontend | 0 | 0 | 0 | 3 | 4 |
| Geo | 1 | 1 | 0 | 1 | 4 |
| IA | 0 | 0 | 0 | 1 | 6 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0201@1.2` | [GEO-0201](../../08-delivery/issues/GEO-0201.md) — Configurar FastAPI | `IMPLEMENTATION_OWNER` | GEO-0001;GEO-0005 | [plano](../../08-delivery/file-plans/GEO-0201.md) | [plano](../../08-delivery/test-plans/GEO-0201.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0202@1.2` | [GEO-0202](../../08-delivery/issues/GEO-0202.md) — Configurar PostgreSQL + PostGIS | `IMPLEMENTATION_OWNER` | GEO-0001 | [plano](../../08-delivery/file-plans/GEO-0202.md) | [plano](../../08-delivery/test-plans/GEO-0202.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0203@1.2` | [GEO-0203](../../08-delivery/issues/GEO-0203.md) — Implementar repositórios | `IMPLEMENTATION_OWNER` | GEO-0202;GEO-0101;GEO-0102;GEO-0103;GEO-0104 | [plano](../../08-delivery/file-plans/GEO-0203.md) | [plano](../../08-delivery/test-plans/GEO-0203.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0204@1.2` | [GEO-0204](../../08-delivery/issues/GEO-0204.md) — Endpoints de projeto | `IMPLEMENTATION_OWNER` | GEO-0201;GEO-0203;GEO-0101 | [plano](../../08-delivery/file-plans/GEO-0204.md) | [plano](../../08-delivery/test-plans/GEO-0204.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0205@1.2` | [GEO-0205](../../08-delivery/issues/GEO-0205.md) — Endpoints de fonte de dados | `IMPLEMENTATION_OWNER` | GEO-0201;GEO-0203;GEO-0102 | [plano](../../08-delivery/file-plans/GEO-0205.md) | [plano](../../08-delivery/test-plans/GEO-0205.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0206@1.2` | [GEO-0206](../../08-delivery/issues/GEO-0206.md) — RunRegistry e estrutura de artefatos | `IMPLEMENTATION_OWNER` | GEO-0201;GEO-0202;FOUND-0019;FOUND-0020;FOUND-0023 | [plano](../../08-delivery/file-plans/GEO-0206.md) | [plano](../../08-delivery/test-plans/GEO-0206.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0207@1.2` | [GEO-0207](../../08-delivery/issues/GEO-0207.md) — Contratos HTTP mínimos | `IMPLEMENTATION_OWNER` | GEO-0201;GEO-0204;GEO-0205;GEO-0206 | [plano](../../08-delivery/file-plans/GEO-0207.md) | [plano](../../08-delivery/test-plans/GEO-0207.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-2-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-2-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-2-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-2-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-2-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
