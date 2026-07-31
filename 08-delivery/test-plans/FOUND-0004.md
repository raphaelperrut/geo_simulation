# Plano de testes e critérios — FOUND-0004

- **Issue:** Definir convenções de módulos e limite de tamanho
- **Ocorrência:** `FOUND-0004@A0.1`
- **Status de execução:** `PASS_AUTHOR_VALIDATION_AWAITING_CODEX_RE_REVIEW`
- **Fonte canônica:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Evidência agregada:** `/10-audit/evidence/FOUND-0004/A0.1/review.json`
- **Regra:** não criar novos `criterion_id`; requisitos específicos são
  sub-oráculos de GATE-03 e GATE-04.

## Perfis de execução

| Perfil | Comando |
|---|---|
| teste focado | `.venv/Scripts/python.exe -m unittest tools.architecture.tests.test_check_modularity` |
| modularidade | `make modularity` ou `corepack pnpm@11.15.0 run modularity` |
| boundaries consumidos | `.venv/Scripts/python.exe tools/architecture/check_dependencies.py` |
| lint | `make lint` |
| format | `make format-check` |
| typecheck | `make typecheck` |
| doctor | `make doctor` |
| Phase F | `.venv/Scripts/python.exe 10-audit/validate_phase_f.py` |
| readiness | `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py` |

## Critérios canônicos

| ID | Critério | Oráculo | Evidência | Estado |
|---|---|---|---|---|
| `AC-FOUND-0004-GATE-01` | não inventa requisito de produto | diff contra issue, D-01–D-16, ADR-011/012/041 e file plan | `review.json#/criteria/AC-FOUND-0004-GATE-01` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0004-GATE-02` | preserva invariantes aplicáveis | revisão confirma `N/A` para produto/API/banco/Geo/IA e ausência de mudança de contratos/dados | `review.json#/criteria/AC-FOUND-0004-GATE-02` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0004-GATE-03` | sem ciclo, redundância ou módulo genérico sem owner | checker de boundaries + sub-oráculos de nomes, responsabilidade, duplicação e tooling | `review.json#/criteria/AC-FOUND-0004-GATE-03` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0004-GATE-04` | checks aplicáveis passam | teste focado, modularity, lint, format-check, typecheck, doctor e validadores afetados retornam zero | `review.json#/criteria/AC-FOUND-0004-GATE-04` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0004-GATE-05` | revisão independente concluída | `HUMAN_INDEPENDENT_REVIEW` permanece waiver, nunca PASS; CODEX_REVIEW focado sem BLOCKER/HIGH e controles compensatórios | `review.json#/criteria/AC-FOUND-0004-GATE-05` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0004-GATE-06` | evidências anexadas ao handoff | JSON válido com comandos, exit codes, hashes, findings, rollback e status single-owner | `review.json#/criteria/AC-FOUND-0004-GATE-06` | `PASS_AUTHOR_VALIDATION` |

### Semântica da projeção Phase F

`PHASE_F_CRITERIA_TEST_MATRIX.csv` é uma projeção de planejamento: o validator
canônico exige literalmente `execution_status=NOT_EXECUTED` e preserva
`implementation_status=NOT_STARTED` nas matrizes de ocorrência/issue. Esses
campos não são ledger operacional. Os resultados factuais ficam somente neste
plano e no bundle agregado apontado por `planned_evidence`; os seis paths foram
reconciliados para `review.json#/criteria/<criterion_id>`. Assim,
`PASS_AUTHOR_VALIDATION` não é projetado como execução Phase F e o waiver de
GATE-05 continua sem ser convertido em PASS.

## Sub-oráculos de GATE-03

| Sub-oráculo | Expectativa |
|---|---|
| file lines | 398/399 passam; 400/401 falham |
| function lines | 48/49 passam; 50/51 falham |
| função Python | def, async, método, static/class method, constructor, property, setter, decorator e nested são contados |
| função JS/TS | callback, arrow, function expression, constructor, React component e hook são cobertos por ESLint/normalização |
| complexidade | Ruff e ESLint: 9/10 passam; 11 falha; sem equivalência semântica inventada |
| nomes | denylist falha; nome coeso passa; composition root/barrel classificados passam; warning-list gera warning |
| responsabilidade | apenas sinais estruturais; sem alegação de prova semântica |
| duplicação | abaixo de 5 linhas/50 tokens passa; no/acima do limiar e entre arquivos falha; exclusão somente exata |
| dead code | imports/locals Python e locals/parâmetros TS no alcance real; exports/registries/framework registration não recebem heurística frágil |
| tooling legado | novo/modificado bloqueia; intocado gera `LEGACY_TOOLING_DEBT` |

## Sub-oráculos de GATE-04

| Sub-oráculo | Expectativa |
|---|---|
| portabilidade | paths Windows/POSIX normalizados, LF/CRLF iguais, UTF-8 determinístico, BOM/encoding inválido fail-closed |
| operação | config ausente/inválida, ferramenta ausente, versão divergente e exceção inválida retornam 2 |
| zero targets | retorna 3, nunca sucesso |
| determinismo | descoberta ordenada e stdout byte-idêntico |
| integração | `make modularity` chama o entrypoint único; doctor não executa full scan |
| CI | `.github/workflows/*` sem mudança; `DEFERRED_TO_GEO-0004` |

## Fixtures que não são integração real

Fixtures e mocks unitários exercitam parsing/normalização. Caracterização real
separada executa Ruff, TypeScript compiler e jscpd instalados. Nenhum mock é
apresentado como integração.

## Validações transversais

Phase F e Final Readiness são executadas porque projeções centrais da Fase F
são alteradas e o gate A0_START exige preservação A–G. A suíte A–G completa não
é executada automaticamente: validadores A–E/G não foram alterados e não há
impacto transversal nesses domínios.

## Rollback

Após rollback, repetir teste focado, modularity, lint, format-check, typecheck,
doctor, Phase F e Final Readiness. Checks não executados permanecem
`NOT_EXECUTED`; waiver não vira `PASS`.
