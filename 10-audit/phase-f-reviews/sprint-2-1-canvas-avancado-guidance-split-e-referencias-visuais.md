# Revisão Sprint por Sprint — 2.1 — Canvas avançado, guidance split e referências visuais

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.12`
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
| API | 0 | 0 | 0 | 0 | 7 |
| Banco | 0 | 0 | 0 | 0 | 7 |
| Frontend | 5 | 0 | 0 | 0 | 2 |
| Geo | 6 | 0 | 0 | 1 | 0 |
| IA | 0 | 0 | 0 | 0 | 7 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-0306@2.1` | [GEO-0306](../../08-delivery/issues/GEO-0306.md) — Swipe antes/depois no mapa | `IMPLEMENTATION_OWNER` | GEO-0302;GEO-0605 | [plano](../../08-delivery/file-plans/GEO-0306.md) | [plano](../../08-delivery/test-plans/GEO-0306.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0606@2.1` | [GEO-0606](../../08-delivery/issues/GEO-0606.md) — Action badges contextuais | `IMPLEMENTATION_OWNER` | GEO-0605 | [plano](../../08-delivery/file-plans/GEO-0606.md) | [plano](../../08-delivery/test-plans/GEO-0606.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0702@2.1` | [GEO-0702](../../08-delivery/issues/GEO-0702.md) — Path/scribble edit | `IMPLEMENTATION_OWNER` | GEO-0701 | [plano](../../08-delivery/file-plans/GEO-0702.md) | [plano](../../08-delivery/test-plans/GEO-0702.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0705@2.1` | [GEO-0705](../../08-delivery/issues/GEO-0705.md) — Ferramentas de markup assistido | `IMPLEMENTATION_OWNER` | GEO-0701;GEO-0702;GEO-0703 | [plano](../../08-delivery/file-plans/GEO-0705.md) | [plano](../../08-delivery/test-plans/GEO-0705.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0706@2.1` | [GEO-0706](../../08-delivery/issues/GEO-0706.md) — Separação clean base/guidance | `IMPLEMENTATION_OWNER` | GEO-0702;GEO-0703 | [plano](../../08-delivery/file-plans/GEO-0706.md) | [plano](../../08-delivery/test-plans/GEO-0706.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0707@2.1` | [GEO-0707](../../08-delivery/issues/GEO-0707.md) — Reference assets na UI | `IMPLEMENTATION_OWNER` | GEO-0301;GEO-0701 | [plano](../../08-delivery/file-plans/GEO-0707.md) | [plano](../../08-delivery/test-plans/GEO-0707.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-0708@2.1` | [GEO-0708](../../08-delivery/issues/GEO-0708.md) — Rasterização segura de marcações | `IMPLEMENTATION_OWNER` | GEO-0702;GEO-0703;GEO-0503 | [plano](../../08-delivery/file-plans/GEO-0708.md) | [plano](../../08-delivery/test-plans/GEO-0708.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-1-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-1-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-1-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-1-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-1-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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
