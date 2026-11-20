# Plano de testes e critérios — FOUND-0050

- **Issue:** Definir backup, restore e consistência
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m integration_database` — executado nesta tarefa (seletor único do plano; teste de conformance do schema, sem banco/serviço vivo).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0050-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0050-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0050-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0050-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0050-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0050-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0050/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0050@A0.4` | `IMPLEMENTATION_OWNER` | Planejar cobertura de banco, objetos, configs e manifests. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe fd2e1afdd993

`contexts/storage/tests/test_backup_restore.py` usa o marker `integration_database` nos testes de conformance do schema (JSON Schema 2020-12 via `jsonschema.Draft202012Validator` + `FormatChecker`) e cobre: fixtures válida/inválida, cobertura obrigatória de banco/objetos/configs/manifests, imutabilidade, tenant, RESTORED só com verificação completa e regras de domínio (`BackupSet`, `RestorePoint`).

Contagens recalculadas dos arquivos reais:

- `pytest -m integration_database`: 18 → 25 passed (+7: 1 de exemplos + 6 casos parametrizados de rejeição); 1 skipped inalterado; deselected 932 → 936 (+4 testes de domínio sem o marker).
- `PHASE_F_FILE_PLAN_MATRIX`: 2.438 → 2.450 (+12): `DELIVERY` 1.070 → 1.074 (+4: domínio, teste, 2 fixtures); `PHASE_F_ADMIN` 1.085 → 1.093 (+8); `EVIDENCE` 283 inalterado.
- Registro de colisões inalterado (68).

## Resultado final

Os comandos do GATE-04 saíram com código 0. GATE-05 = `WAIVED_BY_OWNER_SOLO_DEV` (expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`). Detalhes no `review.json`.
