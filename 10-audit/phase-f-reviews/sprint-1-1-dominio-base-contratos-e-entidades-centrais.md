# Revisão Sprint por Sprint — 1.1 — Domínio base, contratos e entidades centrais

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `0.3`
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
| Banco | 0 | 1 | 0 | 0 | 4 |
| Frontend | 0 | 0 | 0 | 0 | 5 |
| Geo | 0 | 4 | 0 | 0 | 1 |
| IA | 0 | 1 | 0 | 0 | 4 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0101@1.1` | [GEO-0101](../../08-delivery/issues/GEO-0101.md) — Modelar Project, Scene e Layer | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0101.md) | [plano](../../08-delivery/test-plans/GEO-0101.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0102@1.1` | [GEO-0102](../../08-delivery/issues/GEO-0102.md) — Modelar DataSource e ProviderPolicy | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0102.md) | [plano](../../08-delivery/test-plans/GEO-0102.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0103@1.1` | [GEO-0103](../../08-delivery/issues/GEO-0103.md) — Modelar LicenseAttestation | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0103.md) | [plano](../../08-delivery/test-plans/GEO-0103.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0104@1.1` | [GEO-0104](../../08-delivery/issues/GEO-0104.md) — Modelar EditJob e EditOperation | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0104.md) | [plano](../../08-delivery/test-plans/GEO-0104.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0105@1.1` | [GEO-0105](../../08-delivery/issues/GEO-0105.md) — Criar contratos dos backends | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/GEO-0105.md) | [plano](../../08-delivery/test-plans/GEO-0105.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-1-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-1-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-1-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-1-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-1-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
