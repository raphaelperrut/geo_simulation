# Plano de testes e critérios — FOUND-0054

- **Issue:** Criar doctor documental da arquitetura
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; inclui `10-audit/tests` e `validate_architecture_docs.py --check`; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa (GATE-04); resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0054-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0054-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0054-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0054-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0054-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0054-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0054/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0054@A0.4` | `POLICY_OWNER` | Validar links, contagens, IDs, status e checksums. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 12471f8048ac

Framework `unittest` (sem markers pytest). Testes novos em `10-audit/tests/test_validate_architecture_docs.py` (9 testes): `test_repository_records_are_in_sync`, `test_sync_is_idempotent`, `test_check_does_not_write`, `test_delivery_line_change_diverges_then_sync_reconciles`, `test_hand_edited_derived_record_is_reported`, `test_new_issue_adds_rows_to_every_matrix_and_counts`, `test_path_rename_updates_collision_rows_and_keeps_issue_ids`, `test_done_without_waiver_is_reported`, `test_broken_link_is_reported`. Comando: `python -m unittest discover -s 10-audit/tests -p 'test_validate_architecture_docs.py'` (também coberto por `make test`).

Contagens recalculadas dos arquivos reais:

- `PHASE_F_FILE_PLAN_MATRIX`: 2458 → 2467 (+9); `DELIVERY` 1075 → 1076 (+1, o arquivo de teste); `PHASE_F_ADMIN` 1100 → 1108 (+8: Makefile, AGENTS.md e as seis ampliações de registro/documento); `EVIDENCE` 283.
- `make test` (`10-audit`): 116 → 125 testes (+9 novos), todos OK.
- Colisões: inalteradas, nenhuma removida.

GATE-05 = `WAIVED_BY_OWNER_SOLO_DEV` (ADR-084; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`).
