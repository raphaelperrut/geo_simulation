# Plano de testes e critérios — FOUND-0043

- **Issue:** Materializar Quality Gate Contract
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m geo` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m ai_conformance` — executado nesta tarefa; resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0043-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0043-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0043-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0043-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0043-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0043-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0043/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0043@A0.4` | `IMPLEMENTATION_OWNER` | Definir métricas, thresholds, evidências e overrides. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe afefb6dc7078

`contexts/processing/tests/test_quality_gate.py` (8 testes) usa `pytestmark = [geo, ai_conformance]`: ambos os seletores são normativos e nenhuma superfície é CONTRACT (Geo=CONSUMER, IA=CONSUMER); a suíte completa coleta cada teste uma vez. Cobre reuso por `$ref` sem redeclarar enums, enums do domínio = enums do schema compartilhado, 3 eixos de categoria, fixture inválida (categoria fora do enum, métrica inexistente, operator inválido, `override_allowed` com tipo errado, enum redeclarado, justificativa solta), BLIND_REQUIRED ⇒ evidência, Override vinculado a Evidence, tenancy/lineage/imutabilidade.

Contagens: 2363→2374 linhas (+4 DELIVERY, +7 PHASE_F_ADMIN; a row stale de `/tests/conformance/` foi reescrita sem nova linha), 1063→1067 DELIVERY, 1017→1024 PHASE_F_ADMIN; EVIDENCE=283 inalterado. Seis gates inalterados.
Gate 05: waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`, expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, sem PASS.

## Resultado final

Ver comandos e resultados brutos em `review.json` (ocorrência A0.4).
