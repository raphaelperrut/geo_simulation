# Plano de testes e critérios — FOUND-0044

- **Issue:** Definir taxonomia de erros
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m contract_api` — executado nesta tarefa; resultado bruto em `review.json`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0044-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0044-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0044-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0044-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0044-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0044-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0044/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0044@A0.4` | `IMPLEMENTATION_OWNER` | Criar códigos estáveis, retryability e safe messages. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe e6f48c4032ba

`contexts/processing/tests/test_error_taxonomy.py` usa o marker `contract_api` e cobre: exemplos válido/inválido, projeção byte-equal em `05-contracts`, `schema_version` const `1.0.0`, 11 categorias exatas de `ERRORS.md`, retryability (ADR-035), mapping exceção→erro público e fallback `INTERNAL_ERROR`, corpus de segredos (JWT, bearer, chave AWS) na exceção sem vazamento, redação por chave e allowlist de `details`, sanitização de controle/newline (log injection), `correlation_id` opaco gerado no servidor, isolamento entre dois tenants e invariantes frozen/ValueError. `integration_database` é N/A.

Contagens: 2374→2385 linhas (−1 row DELIVERY stale, +5 DELIVERY, +7 PHASE_F_ADMIN), 1067→1071 DELIVERY, 1024→1031 PHASE_F_ADMIN; EVIDENCE=283 inalterado (a row de evidência passou a `EXISTS`). Referências ao caminho stale `.yaml` nas matrizes de dependência/revisão (FOUND-0045, GEO-2606) apontadas para o contrato real. Seis gates inalterados.
Gate 05: waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV`, expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, sem PASS.

## Resultado final

Ver comandos e resultados brutos em `review.json` (ocorrência A0.4).
