# Plano de testes e critérios — FOUND-0002

- **Issue:** Configurar regras automáticas de dependência
- **Status de execução:** `PASS_CORRECTION_AUTHOR_VALIDATION` — 41/41 testes focados passaram na rodada única de correção; re-review separado permanece pendente
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução autorizados

- `.venv/Scripts/python.exe -m unittest discover -s tools/architecture/tests -p "test_*.py"` (Windows) ou equivalente POSIX — unitários e integração real com Import Linter.
- `.venv/Scripts/python.exe tools/architecture/check_dependencies.py --root .` — checker comum local/CI, sempre com Import Linter sem cache quando houver packages Python importáveis.
- `corepack pnpm@11.15.0 run lint` — Ruff e ESLint nos seletores materializados.
- `corepack pnpm@11.15.0 run format-check` — verificação sem autofix.
- `corepack pnpm@11.15.0 run typecheck` — mypy e TypeScript `--noEmit`.
- `.venv/Scripts/python.exe tools/toolchain/doctor.py` — pins, locks, runtimes e invariantes da toolchain.
- `.venv/Scripts/python.exe 10-audit/validate_phase_f.py` e `.venv/Scripts/python.exe 10-audit/final_readiness.py --update/--check` — matrizes e projeções geradas.

`make test` permanece fora desta ocorrência e sob ownership da FOUND-0009.

## Cobertura específica

- positivos: import no mesmo contexto, `adapter → application`, `application → domain`, composição autorizada e árvore sem módulos importáveis;
- negativos: direções internas proibidas, cross-context no core, framework no core, ciclos Python/TypeScript diretos e indiretos, import interno não resolvido, frontend acessando internals, manifest/matriz inconsistentes e sintaxe TypeScript relevante não analisável;
- propriedades: diagnóstico determinístico, ordenação estável e integração real do `import-linter==2.13` sobre packages temporários importáveis;
- árvore real: reporta explicitamente zero packages Python importáveis quando esse for o estado factual, sem declarar boundary real exercitada.
- regressões do primeiro review: camada canônica exata e package glue fail-closed (`F-001`), exclusão de `tests` dos grafos e contagens de produção (`F-002`), boundary cross-context orientado pelo alvo e contratos Import Linter para todas as origens de produção (`F-003`), resolução Python exata conforme `ast.Import`/`ast.ImportFrom` (`F-004`) e parsing TypeScript/TSX pela Compiler API pinada (`F-005`);
- TypeScript/TSX: imports e exports estáticos multiline, `import type`, side-effect import, import dinâmico literal, rejeição determinística de import dinâmico não literal e ausência de falsos positivos em comentários, strings e template strings;
- probes dirigidos: nove execuções independentes em diretórios temporários cobrem os cinco findings, inclusive Import Linter real positivo e negativo sem mocks.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0002-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-01` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0002-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-02` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0002-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `DEPENDENCY_BOUNDARY_VALIDATION` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-03` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0002-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `TOOLCHAIN_GATE_VALIDATION` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-04` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0002-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `HUMAN_INDEPENDENT_REVIEW` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-05` | `NOT_EXECUTED` |
| `AC-FOUND-0002-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `EVIDENCE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0002/A0.1/review.json#/criteria/AC-FOUND-0002-GATE-06` | `PASS_AUTHOR_VALIDATION` |

## Resultados locais factuais

| Gate | Resultado |
|---|---|
| unitários do checker + integração real Import Linter | `PASS` — 41/41 (19 originais preservados, 22 regressões de correção) |
| checker na árvore real | `PASS` — 1 Python, 0 TypeScript, 0 packages Python de contexto importáveis, 0 violações |
| probes dirigidos F-001 a F-005 | `PASS` — 9/9 |
| Ruff check / format-check | `PASS` — 2 arquivos Python alterados na correção |
| mypy strict | `PASS` — 2 arquivos Python alterados na correção |
| TypeScript `--noEmit` | `PASS` |
| doctor | `PASS` — 81/81 |
| Phase F administrativo | `PASS` — 382 dependências, 61 colisões, 0 erros |

O estado `0 packages` é factual e não é tratado como violação nem como exercício de boundaries reais pelo Import Linter. A prova de enforcement é o teste com dois packages temporários importáveis e execução sem cache.

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0002@A0.1` | `IMPLEMENTATION_OWNER` | Adicionar checks de ciclos, imports proibidos e boundaries no CI. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.
