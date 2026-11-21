# Plano de testes e critérios — FOUND-0056

- **Issue:** Emitir gate A0 Ready for Implementation Planning
- **Status de execução:** `EXECUTED` (tarefa vmpipe 66307bf48876)
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo: executado, exit 0 (ver review.json).
- `make typecheck` — seletor normativo: executado, exit 0 (ver review.json).
- `make test` — seletor normativo: executado, exit 0 (ver review.json).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0056-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-01) | `PASS` |
| `AC-FOUND-0056-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-02) | `PASS` |
| `AC-FOUND-0056-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-03) | `PASS` |
| `AC-FOUND-0056-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-04) | `PASS` |
| `AC-FOUND-0056-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-05) | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0056-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0056/A0.4/review.json` (criterion_id AC-FOUND-0056-GATE-06) | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0056@A0.4` | `POLICY_OWNER` | Só liberar Sprint 0.1 após Fase B concluída e A0 com PASS. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 66307bf48876

Resultados reais em `review.json` (make lint, typecheck, test, doctor). Decisão: `10-audit/A0_READY_FOR_IMPLEMENTATION_GATE.md` (`GO_WITH_CONDITIONS`). Sem contagem de testes nova: nenhum teste criado. Run do CI do PR: `PENDING_CI_RUN`.
