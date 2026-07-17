# Revisão Sprint por Sprint — A0.3 — Contratos geoespaciais, fontes, prompts, templates e IA

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `A0.1`
- **Ocorrências de issue:** `14`; issues únicas: `14`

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
| API | 0 | 1 | 0 | 0 | 13 |
| Banco | 0 | 3 | 0 | 0 | 11 |
| Frontend | 0 | 1 | 0 | 0 | 13 |
| Geo | 0 | 5 | 1 | 0 | 8 |
| IA | 0 | 6 | 1 | 0 | 7 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `FOUND-0029@A0.3` | [FOUND-0029](../../08-delivery/issues/FOUND-0029.md) — Materializar Geospatial Reference Contract | `IMPLEMENTATION_OWNER` | FOUND-0006 | [plano](../../08-delivery/file-plans/FOUND-0029.md) | [plano](../../08-delivery/test-plans/FOUND-0029.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0030@A0.3` | [FOUND-0030](../../08-delivery/issues/FOUND-0030.md) — Definir primitives tela–mapa–raster–pixel | `IMPLEMENTATION_OWNER` | FOUND-0029 | [plano](../../08-delivery/file-plans/FOUND-0030.md) | [plano](../../08-delivery/test-plans/FOUND-0030.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0031@A0.3` | [FOUND-0031](../../08-delivery/issues/FOUND-0031.md) — Definir pipeline de validação COG | `IMPLEMENTATION_OWNER` | FOUND-0029;FOUND-0023 | [plano](../../08-delivery/file-plans/FOUND-0031.md) | [plano](../../08-delivery/test-plans/FOUND-0031.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0032@A0.3` | [FOUND-0032](../../08-delivery/issues/FOUND-0032.md) — Materializar Provider Policy Contract | `IMPLEMENTATION_OWNER` | FOUND-0016 | [plano](../../08-delivery/file-plans/FOUND-0032.md) | [plano](../../08-delivery/test-plans/FOUND-0032.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0033@A0.3` | [FOUND-0033](../../08-delivery/issues/FOUND-0033.md) — Materializar Remote Source Gateway Contract | `IMPLEMENTATION_OWNER` | FOUND-0032 | [plano](../../08-delivery/file-plans/FOUND-0033.md) | [plano](../../08-delivery/test-plans/FOUND-0033.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0034@A0.3` | [FOUND-0034](../../08-delivery/issues/FOUND-0034.md) — Materializar Prompt Bundle Contract | `IMPLEMENTATION_OWNER` | FOUND-0006 | [plano](../../08-delivery/file-plans/FOUND-0034.md) | [plano](../../08-delivery/test-plans/FOUND-0034.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0035@A0.3` | [FOUND-0035](../../08-delivery/issues/FOUND-0035.md) — Materializar Edit Case Registry Contract | `IMPLEMENTATION_OWNER` | FOUND-0034 | [plano](../../08-delivery/file-plans/FOUND-0035.md) | [plano](../../08-delivery/test-plans/FOUND-0035.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0036@A0.3` | [FOUND-0036](../../08-delivery/issues/FOUND-0036.md) — Materializar Template Lifecycle Contract | `IMPLEMENTATION_OWNER` | FOUND-0035 | [plano](../../08-delivery/file-plans/FOUND-0036.md) | [plano](../../08-delivery/test-plans/FOUND-0036.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0037@A0.3` | [FOUND-0037](../../08-delivery/issues/FOUND-0037.md) — Materializar AI Backend Contract | `IMPLEMENTATION_OWNER` | FOUND-0006 | [plano](../../08-delivery/file-plans/FOUND-0037.md) | [plano](../../08-delivery/test-plans/FOUND-0037.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0038@A0.3` | [FOUND-0038](../../08-delivery/issues/FOUND-0038.md) — Materializar Capability Registry | `IMPLEMENTATION_OWNER` | FOUND-0037 | [plano](../../08-delivery/file-plans/FOUND-0038.md) | [plano](../../08-delivery/test-plans/FOUND-0038.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0039@A0.3` | [FOUND-0039](../../08-delivery/issues/FOUND-0039.md) — Materializar Routing Contract | `IMPLEMENTATION_OWNER` | FOUND-0037;FOUND-0038 | [plano](../../08-delivery/file-plans/FOUND-0039.md) | [plano](../../08-delivery/test-plans/FOUND-0039.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0040@A0.3` | [FOUND-0040](../../08-delivery/issues/FOUND-0040.md) — Materializar Execution Plan Contract | `IMPLEMENTATION_OWNER` | FOUND-0019;FOUND-0034;FOUND-0039 | [plano](../../08-delivery/file-plans/FOUND-0040.md) | [plano](../../08-delivery/test-plans/FOUND-0040.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0041@A0.3` | [FOUND-0041](../../08-delivery/issues/FOUND-0041.md) — Materializar Model Manifest Contract | `IMPLEMENTATION_OWNER` | FOUND-0037;FOUND-0038 | [plano](../../08-delivery/file-plans/FOUND-0041.md) | [plano](../../08-delivery/test-plans/FOUND-0041.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0042@A0.3` | [FOUND-0042](../../08-delivery/issues/FOUND-0042.md) — Executar review independente dos contratos geo/IA | `VALIDATION_OWNER` | FOUND-0029;FOUND-0033;FOUND-0036;FOUND-0040;FOUND-0041 | [plano](../../08-delivery/file-plans/FOUND-0042.md) | [plano](../../08-delivery/test-plans/FOUND-0042.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-A0-3-01` | todas as issues possuem evidência e revisão independente; | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-3-02` | nenhuma decisão de requisito foi presumida; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-3-03` | contratos/ADRs/matriz estão coerentes; | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-3-04` | checks automáticos aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-3-05` | rollback e pendências estão documentados; | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-3-06` | gate de saída foi emitido explicitamente. | Documento de gate emitido explicitamente como PASS ou FAIL, referenciando evidências e blockers. | `NOT_EXECUTED` |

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
