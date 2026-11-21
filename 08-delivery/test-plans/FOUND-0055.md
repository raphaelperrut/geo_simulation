# Plano de testes e critérios — FOUND-0055

- **Issue:** Executar Architecture Conformance Review
- **Status de execução:** `EXECUTED_WITH_LIMITATIONS` — tarefa vmpipe 5b209183aebe; GATE-05 `WAIVED_BY_OWNER_SOLO_DEV`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m geo` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m ai_conformance` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0055-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-01.json` | `NOT_EXECUTED` |
| `AC-FOUND-0055-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-02.json` | `NOT_EXECUTED` |
| `AC-FOUND-0055-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-03.json` | `NOT_EXECUTED` |
| `AC-FOUND-0055-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-04.json` | `NOT_EXECUTED` |
| `AC-FOUND-0055-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-05.json` | `NOT_EXECUTED` |
| `AC-FOUND-0055-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0055/gates/AC-FOUND-0055-GATE-06.json` | `NOT_EXECUTED` |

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

## Resultado por critério (review `10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md`; bundle único `10-audit/evidence/FOUND-0055/A0.4/review.json`)

| Critério | Resultado |
|---|---|
| `AC-FOUND-0055-GATE-01` | PASS |
| `AC-FOUND-0055-GATE-02` | PASS_WITH_LIMITATIONS (verificado por leitura; sem DB/API) |
| `AC-FOUND-0055-GATE-03` | PASS |
| `AC-FOUND-0055-GATE-04` | PASS (make lint/typecheck/test/doctor, pytest -m geo, pytest -m ai_conformance, make security-baseline, make supply-chain: exit 0, executados) |
| `AC-FOUND-0055-GATE-05` | WAIVED_BY_OWNER_SOLO_DEV (não é PASS) |
| `AC-FOUND-0055-GATE-06` | PASS (link do run de CI pendente da publicação do PR) |

Evidência por gate consolidada no `review.json` (sem arquivos em `gates/`, como FOUND-0042).
