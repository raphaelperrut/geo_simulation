# Revisão Sprint por Sprint — A0.2 — Tenancy, persistência, execução e artefatos

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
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
| API | 0 | 4 | 0 | 0 | 10 |
| Banco | 0 | 9 | 2 | 0 | 3 |
| Frontend | 0 | 0 | 0 | 0 | 14 |
| Geo | 0 | 0 | 0 | 1 | 13 |
| IA | 0 | 0 | 0 | 0 | 14 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `FOUND-0015@A0.2` | [FOUND-0015](../../08-delivery/issues/FOUND-0015.md) — Definir schema base multi-tenant | `IMPLEMENTATION_OWNER` | FOUND-0007 | [plano](../../08-delivery/file-plans/FOUND-0015.md) | [plano](../../08-delivery/test-plans/FOUND-0015.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0016@A0.2` | [FOUND-0016](../../08-delivery/issues/FOUND-0016.md) — Definir autorização contextual server-side | `IMPLEMENTATION_OWNER` | FOUND-0015 | [plano](../../08-delivery/file-plans/FOUND-0016.md) | [plano](../../08-delivery/test-plans/FOUND-0016.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0017@A0.2` | [FOUND-0017](../../08-delivery/issues/FOUND-0017.md) — Criar abstração de Unit of Work | `IMPLEMENTATION_OWNER` | FOUND-0005 | [plano](../../08-delivery/file-plans/FOUND-0017.md) | [plano](../../08-delivery/test-plans/FOUND-0017.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0018@A0.2` | [FOUND-0018](../../08-delivery/issues/FOUND-0018.md) — Definir Transactional Outbox | `IMPLEMENTATION_OWNER` | FOUND-0017 | [plano](../../08-delivery/file-plans/FOUND-0018.md) | [plano](../../08-delivery/test-plans/FOUND-0018.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0019@A0.2` | [FOUND-0019](../../08-delivery/issues/FOUND-0019.md) — Modelar WorkflowRun e Operation | `IMPLEMENTATION_OWNER` | FOUND-0005 | [plano](../../08-delivery/file-plans/FOUND-0019.md) | [plano](../../08-delivery/test-plans/FOUND-0019.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0020@A0.2` | [FOUND-0020](../../08-delivery/issues/FOUND-0020.md) — Modelar Job e TaskAttempt | `IMPLEMENTATION_OWNER` | FOUND-0019 | [plano](../../08-delivery/file-plans/FOUND-0020.md) | [plano](../../08-delivery/test-plans/FOUND-0020.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0021@A0.2` | [FOUND-0021](../../08-delivery/issues/FOUND-0021.md) — Definir idempotência e fingerprints | `IMPLEMENTATION_OWNER` | FOUND-0019;FOUND-0020 | [plano](../../08-delivery/file-plans/FOUND-0021.md) | [plano](../../08-delivery/test-plans/FOUND-0021.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0022@A0.2` | [FOUND-0022](../../08-delivery/issues/FOUND-0022.md) — Definir máquina de estados e cancelamento | `IMPLEMENTATION_OWNER` | FOUND-0020 | [plano](../../08-delivery/file-plans/FOUND-0022.md) | [plano](../../08-delivery/test-plans/FOUND-0022.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0023@A0.2` | [FOUND-0023](../../08-delivery/issues/FOUND-0023.md) — Modelar Artifact e lineage | `IMPLEMENTATION_OWNER` | FOUND-0005 | [plano](../../08-delivery/file-plans/FOUND-0023.md) | [plano](../../08-delivery/test-plans/FOUND-0023.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0024@A0.2` | [FOUND-0024](../../08-delivery/issues/FOUND-0024.md) — Definir política de retenção e garbage collection | `IMPLEMENTATION_OWNER` | FOUND-0023 | [plano](../../08-delivery/file-plans/FOUND-0024.md) | [plano](../../08-delivery/test-plans/FOUND-0024.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0025@A0.2` | [FOUND-0025](../../08-delivery/issues/FOUND-0025.md) — Definir adapter S3/MinIO e naming seguro | `IMPLEMENTATION_OWNER` | FOUND-0023 | [plano](../../08-delivery/file-plans/FOUND-0025.md) | [plano](../../08-delivery/test-plans/FOUND-0025.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0026@A0.2` | [FOUND-0026](../../08-delivery/issues/FOUND-0026.md) — Definir envelope de eventos e correlação | `IMPLEMENTATION_OWNER` | FOUND-0018 | [plano](../../08-delivery/file-plans/FOUND-0026.md) | [plano](../../08-delivery/test-plans/FOUND-0026.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0027@A0.2` | [FOUND-0027](../../08-delivery/issues/FOUND-0027.md) — Criar testes de contrato de persistência e outbox | `IMPLEMENTATION_OWNER` | FOUND-0017;FOUND-0018;FOUND-0023 | [plano](../../08-delivery/file-plans/FOUND-0027.md) | [plano](../../08-delivery/test-plans/FOUND-0027.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0028@A0.2` | [FOUND-0028](../../08-delivery/issues/FOUND-0028.md) — Executar review independente de tenancy e execução | `VALIDATION_OWNER` | FOUND-0015;FOUND-0016;FOUND-0027 | [plano](../../08-delivery/file-plans/FOUND-0028.md) | [plano](../../08-delivery/test-plans/FOUND-0028.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-A0-2-01` | todas as issues possuem evidência e revisão independente; | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-2-02` | nenhuma decisão de requisito foi presumida; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-2-03` | contratos/ADRs/matriz estão coerentes; | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-2-04` | checks automáticos aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-2-05` | rollback e pendências estão documentados; | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-2-06` | gate de saída foi emitido explicitamente. | Documento de gate emitido explicitamente como PASS ou FAIL, referenciando evidências e blockers. | `NOT_EXECUTED` |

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
