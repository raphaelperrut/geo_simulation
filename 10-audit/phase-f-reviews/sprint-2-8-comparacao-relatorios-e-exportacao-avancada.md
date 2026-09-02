# Revisão Sprint por Sprint — 2.8 — Comparação, relatórios e exportação avançada

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.11;2.7`
- **Ocorrências de issue:** `6`; issues únicas: `6`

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
| API | 0 | 0 | 0 | 0 | 6 |
| Banco | 0 | 0 | 0 | 2 | 4 |
| Frontend | 3 | 0 | 0 | 2 | 1 |
| Geo | 5 | 0 | 0 | 1 | 0 |
| IA | 0 | 0 | 0 | 4 | 2 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-1606@2.8` | [GEO-1606](../../08-delivery/issues/GEO-1606.md) — GeoTIFF writer resiliente | `IMPLEMENTATION_OWNER` | GEO-0505 | [plano](../../08-delivery/file-plans/GEO-1606.md) | [plano](../../08-delivery/test-plans/GEO-1606.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2202@2.8` | [GEO-2202](../../08-delivery/issues/GEO-2202.md) — Diferença visual e por classe | `IMPLEMENTATION_OWNER` | GEO-1604;GEO-1802 | [plano](../../08-delivery/file-plans/GEO-2202.md) | [plano](../../08-delivery/test-plans/GEO-2202.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2203@2.8` | [GEO-2203](../../08-delivery/issues/GEO-2203.md) — Relatório de cenário | `IMPLEMENTATION_OWNER` | GEO-2202 | [plano](../../08-delivery/file-plans/GEO-2203.md) | [plano](../../08-delivery/test-plans/GEO-2203.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2303@2.8` | [GEO-2303](../../08-delivery/issues/GEO-2303.md) — Export COG | `IMPLEMENTATION_OWNER` | GEO-2302;GEO-1606 | [plano](../../08-delivery/file-plans/GEO-2303.md) | [plano](../../08-delivery/test-plans/GEO-2303.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2304@2.8` | [GEO-2304](../../08-delivery/issues/GEO-2304.md) — Pacote de auditoria | `COMPATIBLE_EXTENSION` | GEO-0903;GEO-1004 | [plano](../../08-delivery/file-plans/GEO-2304.md) | [plano](../../08-delivery/test-plans/GEO-2304.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-2305@2.8` | [GEO-2305](../../08-delivery/issues/GEO-2305.md) — Metadados de proveniência em GeoTIFF/COG | `IMPLEMENTATION_OWNER` | GEO-2302;GEO-2303;GEO-2304 | [plano](../../08-delivery/file-plans/GEO-2305.md) | [plano](../../08-delivery/test-plans/GEO-2305.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-2-8-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-2-8-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-2-8-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-2-8-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-2-8-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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

A demo de GEO-2304@2.8 exige DeliveryManifest completo, interoperability e
manifest recovery C2PA, benchmark de robustez/profiles por formato, verificação
após transformações suportadas e casos negativos/tamper, sem duplicar o MVP.
