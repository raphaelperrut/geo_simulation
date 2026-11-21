# Plano de testes e critérios — FOUND-0052

- **Issue:** Definir fronteira do cliente GIS opcional
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa (GATE-04); resultado bruto em `review.json`.
- `pytest -m contract_api` — executado nesta tarefa; resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0052-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/0` | `PASS` |
| `AC-FOUND-0052-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/1` | `PASS` |
| `AC-FOUND-0052-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/2` | `PASS` |
| `AC-FOUND-0052-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0052-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0052-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0052/A0.4/review.json#/criteria/5` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0052@A0.4` | `IMPLEMENTATION_OWNER` | Documentar consumo por API/OGC/artefatos sem acesso privilegiado. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Contagens (recalculadas dos arquivos reais — tarefa vmpipe ca6b3ab36799)

- `PHASE_F_FILE_PLAN_MATRIX`: 2472 → 2478 (+6): DELIVERY 1076 → 1077 (row `.yaml` stale trocada pelo contrato `.md` e +1 teste); PHASE_F_ADMIN 1113 → 1118 (+5: projeção 05-contracts, `API.md` fonte e projeção, manifesto, Makefile); EVIDENCE 283 → 283.
- Testes de conformidade `contract_api`: 21 → 27 (+6, `test_gis_client_boundary.py`).
- Testes unittest do 10-audit: sem alteração de lógica; contagem de `file_rows` em `occurrence_dependencies.py` regenerada por `make audit-sync`.
