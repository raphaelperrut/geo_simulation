# Plano de testes e critérios — FOUND-0055

- **Issue:** Executar Architecture Conformance Review
- **Status de execução:** `EXECUTED` (tarefa vmpipe 7be656f02ea2)
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo: executado, exit 0 (ver review.json).
- `make typecheck` — seletor normativo: executado, exit 0 (ver review.json).
- `make test` — seletor normativo: executado, exit 0 (ver review.json).
- `pytest -m geo` — seletor normativo: executado, exit 0 (ver review.json).
- `pytest -m ai_conformance` — seletor normativo: executado, exit 0 (ver review.json).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0055-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-01) | `PASS` |
| `AC-FOUND-0055-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-02) | `PASS_WITH_LIMITATIONS` |
| `AC-FOUND-0055-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-03) | `PASS` |
| `AC-FOUND-0055-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-04) | `PASS` |
| `AC-FOUND-0055-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-05) | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0055-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` (criterion_id AC-FOUND-0055-GATE-06) | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0055@A0.4` | `VALIDATION_OWNER` | Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 7be656f02ea2

Resultados reais em `review.json`: make lint 0, make typecheck 0, make test 0, make doctor 0 (82/82), make security-baseline 0, make supply-chain 0, pytest -m geo 0 (150 passed, 845 deselected), pytest -m ai_conformance 0 (154 passed, 841 deselected). Geo/IA são TEST_ONLY. O run do CI do PR é `PENDING_CI_RUN — o run do PR comprova após a publicação`. Contagens recalculadas: baseline = 84 ADRs (83 Accepted + 1 Superseded) vs. 80 do texto da issue (ADR-081..084 posteriores); 16 contratos listados em 05-contracts/README.md vs. 15 da issue (PlannerResult, ADR-081).
