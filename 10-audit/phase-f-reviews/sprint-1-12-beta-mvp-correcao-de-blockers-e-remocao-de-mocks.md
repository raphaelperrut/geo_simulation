# Revisão Sprint por Sprint — 1.12 — Beta MVP, correção de blockers e remoção de mocks

- **Status Fase B:** `APPROVED_WITH_AMENDMENTS`
- **Status Fase F revalidada:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`
- **Implementação:** `NOT_STARTED_OR_PER_OCCURRENCE`
- **Predecessores:** `1.11`
- **Ocorrências de issue:** `8`; issues únicas: `8`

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
| API | 0 | 0 | 1 | 2 | 5 |
| Banco | 1 | 0 | 1 | 2 | 4 |
| Frontend | 1 | 0 | 1 | 2 | 4 |
| Geo | 1 | 0 | 1 | 2 | 4 |
| IA | 1 | 0 | 1 | 2 | 4 |

## Issues revisadas por ocorrência

<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->
| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |
|---|---|---|---|---|---|---:|---|
| `GEO-3001@1.12` | [GEO-3001](../../08-delivery/issues/GEO-3001.md) — Ambiente beta | `IMPLEMENTATION_OWNER` | — | [plano](../../08-delivery/file-plans/GEO-3001.md) | [plano](../../08-delivery/test-plans/GEO-3001.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3002@1.12` | [GEO-3002](../../08-delivery/issues/GEO-3002.md) — Tarefas de validação | `IMPLEMENTATION_OWNER` | GEO-3001@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3002.md) | [plano](../../08-delivery/test-plans/GEO-3002.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3003@1.12` | [GEO-3003](../../08-delivery/issues/GEO-3003.md) — Feedback UX | `IMPLEMENTATION_OWNER` | GEO-3001@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3003.md) | [plano](../../08-delivery/test-plans/GEO-3003.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3004@1.12` | [GEO-3004](../../08-delivery/issues/GEO-3004.md) — Correção de blockers | `IMPLEMENTATION_OWNER` | GEO-3002@1.12 [ISSUE_CLOSURE];GEO-3003@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3004.md) | [plano](../../08-delivery/test-plans/GEO-3004.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3101@1.12` | [GEO-3101](../../08-delivery/issues/GEO-3101.md) — Inventariar mocks/stubs/fixtures | `IMPLEMENTATION_OWNER` | GEO-3002@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3101.md) | [plano](../../08-delivery/test-plans/GEO-3101.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3102@1.12` | [GEO-3102](../../08-delivery/issues/GEO-3102.md) — Substituir por integrações reais | `IMPLEMENTATION_OWNER` | GEO-3101@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3102.md) | [plano](../../08-delivery/test-plans/GEO-3102.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3103@1.12` | [GEO-3103](../../08-delivery/issues/GEO-3103.md) — Bloquear mocks em produção | `IMPLEMENTATION_OWNER` | GEO-3101@1.12 [ISSUE_CLOSURE];GEO-3102@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3103.md) | [plano](../../08-delivery/test-plans/GEO-3103.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
| `GEO-3104@1.12` | [GEO-3104](../../08-delivery/issues/GEO-3104.md) — Revisar modularização | `IMPLEMENTATION_OWNER` | GEO-3102@1.12 [ISSUE_CLOSURE] | [plano](../../08-delivery/file-plans/GEO-3104.md) | [plano](../../08-delivery/test-plans/GEO-3104.md) | YES | `PASS_DOCUMENTAL_REVALIDATED` |
<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->

## Critérios canônicos do sprint

| ID | Critério | Oráculo | Estado |
|---|---|---|---|
| `AC-SPRINT-1-12-01` | Issues atendidas. | Gate agregado: todas as linhas FUNCTIONAL_REQUIREMENT e emendas aplicáveis da issue/sprint devem estar PASS com evidência. | `NOT_EXECUTED` |
| `AC-SPRINT-1-12-02` | Testes passam. | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `NOT_EXECUTED` |
| `AC-SPRINT-1-12-03` | Docs/contratos atualizados. | Inspeção de diff, links e versionamento; schemas/fixtures e contract tests aplicáveis devem passar. | `NOT_EXECUTED` |
| `AC-SPRINT-1-12-04` | Artefatos/logs rastreáveis. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `NOT_EXECUTED` |
| `AC-SPRINT-1-12-05` | Commit próprio e rollback possível. | PR/commit isolado e procedimento de rollback demonstrado ou testado, com resultado registrado. | `NOT_EXECUTED` |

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

## Emenda Owner — escopo beta 1.12

Nenhuma capability incluída no escopo funcional declarado do beta pode ser falsamente satisfeita por mock, fake ou fixture em substituição à implementação real. Capabilities futuras fora desse escopo não bloqueiam o beta, não recebem implementação falsa nem PASS e permanecem explicitamente futuras.

Beta = MVP acumulado até 1.11. Vetorização, Analysis e analytics avançado são OUT_OF_SCOPE_FOR_BETA_1_12. Fixtures são dados de teste. Blockers devem estar fechados ou o resultado é NO-GO explícito.

Ownership futuro preservado: GEO-0805@2.3 (máscara georreferenciada/GeoJSON), GEO-1901/GEO-1903@2.7 (pipeline de vetorização), GEO-2202@2.8 (Analysis concreta), GEO-2203@2.8 (relatório), GEO-2002/GEO-2004@3.2 e GEO-2101/GEO-2102/GEO-2103@3.3 (evoluções de Analysis). Sem antecipação, enabling slice ou nova dependência beta.
