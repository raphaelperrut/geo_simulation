# Plano de testes e critérios — FOUND-0045

- **Issue:** Definir pacote de diagnóstico por job
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m contract_api` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m integration_database` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m geo` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m ai_conformance` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0045-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0045-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0045-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0045-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0045-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0045-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0045/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0045@A0.4` | `IMPLEMENTATION_OWNER` | Especificar logs, metrics, environment e artefatos redigidos. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 6a7bcf4a2ccb

`contexts/processing/tests/test_diagnostic_bundle.py` usa o marker `contract_api` e cobre: exemplos válido/inválido, projeção byte-equal em `05-contracts`, rejeição pelo contrato, corpus de segredos (JWT, bearer, chave AWS, cookie/password, caminhos locais POSIX/Windows, stack trace, caracteres de controle) sem vazamento, redaction idempotente e limitada, allowlist de environment, rejeição fail-closed de registros de outro tenant/job, ids opacos gerados no servidor, invariantes frozen/ValueError. `integration_database` é N/A.

Contagens: 2385→2395 linhas (−3 rows DELIVERY stale, +5 DELIVERY, +8 PHASE_F_ADMIN), 1071→1073 DELIVERY, 1031→1039 PHASE_F_ADMIN; EVIDENCE=283 inalterado (a row de evidência passou a `EXISTS`). Registro de colisões: `FCR-002` e `FCR-044` removidas (72→70 linhas) pois os caminhos stale deixaram de ser compartilhados. Seis gates inalterados.
Gate 05: waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`, expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, sem PASS.

## Resultado final

Ver comandos e resultados brutos em `review.json` (ocorrência A0.4).
