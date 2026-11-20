# Plano de testes e critérios — FOUND-0031

- **Issue:** Definir pipeline de validação COG
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m geo` — executado nesta tarefa; resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0031-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0031-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0031-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0031-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0031-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0031-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0031/A0.3/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0031@A0.3` | `IMPLEMENTATION_OWNER` | Especificar criação, validação e publicação de COG. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 4c696a52677c

`contexts/raster/tests/test_cog_validation_pipeline.py` usa o marker `geo` e cobre: reuso por `$ref` sem redeclarar `$defs`/enums, projeção byte-equal em `05-contracts`, regras do pipeline (tiled, compressão aprovada, layout byte-range, media type, DERIVED_FROM sem sobrescrever fonte, staging invisível, COG check independente, compare-and-set), geospatial reference obrigatória como blocker, janela dentro da grade, overviews coerentes e invariantes frozen do domínio. `integration_database` é N/A.

Contagens: 2322→2334 linhas (−1 row DELIVERY stale, +6 DELIVERY, +7 PHASE_F_ADMIN), 1050→1055 DELIVERY, 989→996 PHASE_F_ADMIN; EVIDENCE=283 inalterado (a row de evidência passou a `EXISTS`). Seis gates inalterados.
Gate 05: waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`, expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, sem PASS.

## Resultado final

Ver comandos e resultados brutos em `review.json` (ocorrência A0.3).
