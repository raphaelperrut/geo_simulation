# Plano de testes e critérios — FOUND-0016

- **Issue:** Definir autorização contextual server-side
- **Status de execução:** `EXECUTED_WITH_ENVIRONMENT_FAILURE`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** resultados factuais abaixo e em review.json; waiver não é PASS.

## Perfis de execução materializados

- `.venv/bin/python -m pytest -q -rfE --continue-on-collection-errors`.
- `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff check contexts/identity/domain/authorization.py contexts/identity/tests/test_authorization.py`.
- Mesmo prefixo uv: `ruff format --check` nos mesmos arquivos e `mypy --strict contexts/identity/domain/authorization.py`.
- Bateria integral fornecida pelo Owner: arquitetura, typecheck, doctor, governança A–G e roadmap; resultados factuais em review.json.
- `make test` e marker contract_api não são exigidos sem materialização; testes de contrato estão em test_authorization.py.
- GATE-05: waiver do Owner, nunca PASS; expiração A0_1_EXIT.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0016-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-01.json` | `PASS_SELF_CHECK` |
| `AC-FOUND-0016-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-02.json` | `PASS` |
| `AC-FOUND-0016-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-03.json` | `PASS` |
| `AC-FOUND-0016-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-04.json` | `FAIL_ENVIRONMENT` |
| `AC-FOUND-0016-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-05.json` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0016-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-06.json` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0016@A0.2` | `IMPLEMENTATION_OWNER` | Especificar policy checks e matriz papel×escopo×capacidade. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

Resultado: pytest 280 passed, 2 skipped, 241 subtests passed. Skips herdados: PostgreSQL descartável/psql ausente e smoke remoto opcional do roadmap. 38 testes novos de autorização passam. Arquitetura, Ruff, mypy, typecheck e governança A–G passam. Doctor: exit 1, 81/82; pnpm offline falha com ERR_SQLITE_ERROR (cache SQLite não acessível). Não há CI verde. Revisão humana: waiver explícito do Owner, expira A0_1_EXIT; self-check não é review independente. Evidências e comandos em review.json; handoff na issue.
