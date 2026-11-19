# Plano de testes e critérios — FOUND-0036

- **Issue:** Materializar Template Lifecycle Contract
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m ai_conformance` — seletor efetivo desta issue (contrato sem banco; `integration_database` é boilerplate reconciliado, sem runtime de banco).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0036-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0036-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0036-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0036-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0036-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0036-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0036/A0.3/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0036@A0.3` | `IMPLEMENTATION_OWNER` | Definir estados, aprovação, compilação e depreciação. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 4cc68c318918

`contexts/catalog/tests/test_template_lifecycle.py` usa marker `ai_conformance`,
Draft202012Validator + FormatChecker e Registry local, sem fetch remoto. Cobre: fixtures próprias,
`$ref` ao schema compartilhado sem redeclarar vocabulário, dataclass frozen, escopo/tenant,
máquina de estados (seção 2), gates por estado herdados do schema (APPROVED/RETIRED/BLOCKED),
igualdade outbox/lineage vs definição e outbox somente metadata. Não representa workflow engine real.
Autorização e existência de artifacts continuam obrigações dos serviços; esta issue não cria runtime.

Contagens: 2219→2232 linhas (+5 DELIVERY e +8 PHASE_F_ADMIN), 1011→1016 DELIVERY,
925→933 PHASE_F_ADMIN; EVIDENCE=283 inalterado. Registry: nova projeção de persistência Catalog.
Seis gates inalterados. `occurrence_dependencies.py` reconciliado com as linhas correntes.
Gate 05: waiver do Owner `WAIVED_BY_OWNER_SOLO_DEV` (ADR-084), expiração A0_1_EXIT, sem PASS.

## Resultado final

Ver comandos e resultados brutos em `review.json` (ocorrência A0.3).
