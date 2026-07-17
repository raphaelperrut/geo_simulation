# Revisão Sprint por Sprint — A0.1 — Fundação modular, boundaries e governança de código

- **Status Fase B:** `APPROVED`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `ENTRY`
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
| Banco | 0 | 1 | 0 | 0 | 13 |
| Frontend | 0 | 0 | 0 | 1 | 13 |
| Geo | 0 | 0 | 0 | 0 | 14 |
| IA | 0 | 0 | 0 | 0 | 14 |

## Issues revisadas por ocorrência

| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `FOUND-0001@A0.1` | [FOUND-0001](../../08-delivery/issues/FOUND-0001.md) — Materializar o layout normativo do monorepo | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/FOUND-0001.md) | [plano](../../08-delivery/test-plans/FOUND-0001.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0002@A0.1` | [FOUND-0002](../../08-delivery/issues/FOUND-0002.md) — Configurar regras automáticas de dependência | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0002.md) | [plano](../../08-delivery/test-plans/FOUND-0002.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0003@A0.1` | [FOUND-0003](../../08-delivery/issues/FOUND-0003.md) — Materializar bounded contexts e owners | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0003.md) | [plano](../../08-delivery/test-plans/FOUND-0003.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0004@A0.1` | [FOUND-0004](../../08-delivery/issues/FOUND-0004.md) — Definir convenções de módulos e limite de tamanho | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0004.md) | [plano](../../08-delivery/test-plans/FOUND-0004.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0005@A0.1` | [FOUND-0005](../../08-delivery/issues/FOUND-0005.md) — Gerar skeleton de domain e application | `IMPLEMENTATION_OWNER` | FOUND-0001;FOUND-0003 | [plano](../../08-delivery/file-plans/FOUND-0005.md) | [plano](../../08-delivery/test-plans/FOUND-0005.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0006@A0.1` | [FOUND-0006](../../08-delivery/issues/FOUND-0006.md) — Centralizar contratos compartilhados | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0006.md) | [plano](../../08-delivery/test-plans/FOUND-0006.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0007@A0.1` | [FOUND-0007](../../08-delivery/issues/FOUND-0007.md) — Definir ownership de migrations | `IMPLEMENTATION_OWNER` | FOUND-0003 | [plano](../../08-delivery/file-plans/FOUND-0007.md) | [plano](../../08-delivery/test-plans/FOUND-0007.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0008@A0.1` | [FOUND-0008](../../08-delivery/issues/FOUND-0008.md) — Configurar lint, typecheck e formatting unificados | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0008.md) | [plano](../../08-delivery/test-plans/FOUND-0008.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0009@A0.1` | [FOUND-0009](../../08-delivery/issues/FOUND-0009.md) — Configurar testes por camada e package | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0009.md) | [plano](../../08-delivery/test-plans/FOUND-0009.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0010@A0.1` | [FOUND-0010](../../08-delivery/issues/FOUND-0010.md) — Criar harness mínimo de arquitetura | `VALIDATION_OWNER` | FOUND-0002;FOUND-0009 | [plano](../../08-delivery/file-plans/FOUND-0010.md) | [plano](../../08-delivery/test-plans/FOUND-0010.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0011@A0.1` | [FOUND-0011](../../08-delivery/issues/FOUND-0011.md) — Definir política de branches, worktrees e ownership | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/FOUND-0011.md) | [plano](../../08-delivery/test-plans/FOUND-0011.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0012@A0.1` | [FOUND-0012](../../08-delivery/issues/FOUND-0012.md) — Criar templates de handoff e rollback fundacional | `IMPLEMENTATION_OWNER` | gate do sprint | [plano](../../08-delivery/file-plans/FOUND-0012.md) | [plano](../../08-delivery/test-plans/FOUND-0012.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0013@A0.1` | [FOUND-0013](../../08-delivery/issues/FOUND-0013.md) — Atualizar AGENTS e context packs para A0 | `IMPLEMENTATION_OWNER` | FOUND-0001 | [plano](../../08-delivery/file-plans/FOUND-0013.md) | [plano](../../08-delivery/test-plans/FOUND-0013.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `FOUND-0014@A0.1` | [FOUND-0014](../../08-delivery/issues/FOUND-0014.md) — Executar review independente da fundação modular | `VALIDATION_OWNER` | FOUND-0001;FOUND-0002;FOUND-0003;FOUND-0010 | [plano](../../08-delivery/file-plans/FOUND-0014.md) | [plano](../../08-delivery/test-plans/FOUND-0014.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-A0-1-01` | todas as issues possuem evidência e revisão independente; | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-1-02` | nenhuma decisão de requisito foi presumida; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-1-03` | contratos/ADRs/matriz estão coerentes; | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-1-04` | checks automáticos aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-1-05` | rollback e pendências estão documentados; | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |
| `AC-SPRINT-A0-1-06` | gate de saída foi emitido explicitamente. | Documento de gate emitido explicitamente como PASS ou FAIL, referenciando evidências e blockers. | `NOT_EXECUTED` |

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
