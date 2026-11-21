# Plano de testes e critérios — FOUND-0053

- **Issue:** Criar matriz ADR–contrato–sprint–issue
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; agora inclui `10-audit/tests`; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa (GATE-04); resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0053-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0053-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0053-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0053-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0053-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0053-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0053/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0053@A0.4` | `POLICY_OWNER` | Garantir cobertura bidirecional e detectar órfãos. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 194534900df4

Framework `unittest` (sem markers pytest). Testes novos, em `10-audit/tests/test_validate_traceability.py` (7 testes), comando real: `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python python -m unittest discover -s 10-audit/tests -p 'test_validate_traceability.py'` (também coberto por `make test`):

- `test_repository_matrix_is_consistent` — matriz do repositório sem órfãos, links quebrados ou drift;
- `test_matrix_schema_preserved_and_bidirectional` — schema `relationship, adr_id, contract_path, sprint, issue_id, sources` e cobertura de todos os ADRs e issues;
- `test_detects_issue_without_upstream_adr`, `test_detects_adr_without_downstream_issue`, `test_detects_contract_without_adr`, `test_detects_broken_links_and_drift` — mutações em cópia temporária da fonte;
- `test_cli_exit_codes` — `--check`, `--update` e código de saída 1 na falha.

Contagens recalculadas dos arquivos reais:

- `ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv`: 1550 linhas = 1473 `ADR_ISSUE_SPRINT` (aresta ADR→issue por sprint; união de `PHASE_B_ISSUE_MATRIX.applicable_adrs` e `PHASE_D_ADR_MATRIX.issues`) + 77 `ADR_CONTRACT` (66 por referência no documento do contrato; 11 por escopo do owner para os 5 contratos sem ADR citado: Analysis 1, Editing 3, Identity 4, Projects 1, Segmentation 2). Cobre 84 ADRs, 230 issues, 35 sprints e 26 contratos (31 linhas da `PHASE_C_CONTRACT_CONTEXT_MATRIX` com 5 `source_path` duplicados). Matriz nova: nenhuma linha removida.
- `make test`: `tools/architecture` 88, `tools/roadmap_cutover` 11, `platform/security` 14, `10-audit` 116 (109 existentes + 7 novos), todos OK (1 skipped inalterado em roadmap).
- `PHASE_F_FILE_PLAN_MATRIX`: 2450 → 2458 (+8); `DELIVERY` 1074 → 1075; `PHASE_F_ADMIN` 1093 → 1100; `EVIDENCE` 283.
- Colisões: 68 inalterado.

## Resultado final

Os comandos do GATE-04 saíram com código 0. GATE-05 = `WAIVED_BY_OWNER_SOLO_DEV` (expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`). Detalhes no `review.json`.
