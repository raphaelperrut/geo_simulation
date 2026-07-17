# Revisão Sprint por Sprint — A0.4 — Qualidade, observabilidade, segurança e conformance gate

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `A0.2;A0.3`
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
| API | 0 | 3 | 0 | 3 | 8 |
| Banco | 0 | 1 | 0 | 3 | 10 |
| Frontend | 0 | 1 | 0 | 1 | 12 |
| Geo | 0 | 0 | 1 | 4 | 9 |
| IA | 0 | 0 | 1 | 4 | 9 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `FOUND-0043@A0.4` | [FOUND-0043](../../08-delivery/issues/FOUND-0043.md) — Materializar Quality Gate Contract | `IMPLEMENTATION_OWNER` | FOUND-0040 | [plano](../../08-delivery/file-plans/FOUND-0043.md) | [plano](../../08-delivery/test-plans/FOUND-0043.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0044@A0.4` | [FOUND-0044](../../08-delivery/issues/FOUND-0044.md) — Definir taxonomia de erros | `IMPLEMENTATION_OWNER` | FOUND-0006 | [plano](../../08-delivery/file-plans/FOUND-0044.md) | [plano](../../08-delivery/test-plans/FOUND-0044.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0045@A0.4` | [FOUND-0045](../../08-delivery/issues/FOUND-0045.md) — Definir pacote de diagnóstico por job | `IMPLEMENTATION_OWNER` | FOUND-0020;FOUND-0044 | [plano](../../08-delivery/file-plans/FOUND-0045.md) | [plano](../../08-delivery/test-plans/FOUND-0045.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0046@A0.4` | [FOUND-0046](../../08-delivery/issues/FOUND-0046.md) — Definir convenções de logs estruturados | `IMPLEMENTATION_OWNER` | FOUND-0026 | [plano](../../08-delivery/file-plans/FOUND-0046.md) | [plano](../../08-delivery/test-plans/FOUND-0046.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0047@A0.4` | [FOUND-0047](../../08-delivery/issues/FOUND-0047.md) — Definir métricas e traces ponta a ponta | `IMPLEMENTATION_OWNER` | FOUND-0046 | [plano](../../08-delivery/file-plans/FOUND-0047.md) | [plano](../../08-delivery/test-plans/FOUND-0047.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0048@A0.4` | [FOUND-0048](../../08-delivery/issues/FOUND-0048.md) — Definir baseline de segurança e segredos | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0048.md) | [plano](../../08-delivery/test-plans/FOUND-0048.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0049@A0.4` | [FOUND-0049](../../08-delivery/issues/FOUND-0049.md) — Definir supply-chain gates e SBOM | `IMPLEMENTATION_OWNER` | FOUND-0048 | [plano](../../08-delivery/file-plans/FOUND-0049.md) | [plano](../../08-delivery/test-plans/FOUND-0049.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0050@A0.4` | [FOUND-0050](../../08-delivery/issues/FOUND-0050.md) — Definir backup, restore e consistência | `IMPLEMENTATION_OWNER` | FOUND-0015;FOUND-0025 | [plano](../../08-delivery/file-plans/FOUND-0050.md) | [plano](../../08-delivery/test-plans/FOUND-0050.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0051@A0.4` | [FOUND-0051](../../08-delivery/issues/FOUND-0051.md) — Definir API-first e geração de clientes | `IMPLEMENTATION_OWNER` | FOUND-0006 | [plano](../../08-delivery/file-plans/FOUND-0051.md) | [plano](../../08-delivery/test-plans/FOUND-0051.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0052@A0.4` | [FOUND-0052](../../08-delivery/issues/FOUND-0052.md) — Definir fronteira do cliente GIS opcional | `IMPLEMENTATION_OWNER` | FOUND-0051 | [plano](../../08-delivery/file-plans/FOUND-0052.md) | [plano](../../08-delivery/test-plans/FOUND-0052.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0053@A0.4` | [FOUND-0053](../../08-delivery/issues/FOUND-0053.md) — Criar matriz ADR–contrato–sprint–issue | `POLICY_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/FOUND-0053.md) | [plano](../../08-delivery/test-plans/FOUND-0053.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0054@A0.4` | [FOUND-0054](../../08-delivery/issues/FOUND-0054.md) — Criar doctor documental da arquitetura | `POLICY_OWNER` | FOUND-0053 | [plano](../../08-delivery/file-plans/FOUND-0054.md) | [plano](../../08-delivery/test-plans/FOUND-0054.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0055@A0.4` | [FOUND-0055](../../08-delivery/issues/FOUND-0055.md) — Executar Architecture Conformance Review | `VALIDATION_OWNER` | FOUND-0043;FOUND-0047;FOUND-0049;FOUND-0054 | [plano](../../08-delivery/file-plans/FOUND-0055.md) | [plano](../../08-delivery/test-plans/FOUND-0055.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0056@A0.4` | [FOUND-0056](../../08-delivery/issues/FOUND-0056.md) — Emitir gate A0 Ready for Implementation Planning | `POLICY_OWNER` | FOUND-0055 | [plano](../../08-delivery/file-plans/FOUND-0056.md) | [plano](../../08-delivery/test-plans/FOUND-0056.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-A0-4-01` | todas as issues possuem evidência e revisão independente; | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-4-02` | nenhuma decisão de requisito foi presumida; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-4-03` | contratos/ADRs/matriz estão coerentes; | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-4-04` | checks automáticos aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-4-05` | rollback e pendências estão documentados; | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-4-06` | gate de saída foi emitido explicitamente. | Documento de gate emitido explicitamente como PASS ou FAIL, referenciando evidências e blockers. | `NOT_EXECUTED` |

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
