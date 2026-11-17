# Plano de testes e critérios — FOUND-0034

- **Issue:** Materializar Prompt Bundle Contract
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m ai_conformance` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0034-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0034-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0034-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0034-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0034-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/4` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0034-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0034/A0.3/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0034@A0.3` | `IMPLEMENTATION_OWNER` | Definir bundle reproduzível, hashes e compiler metadata. | YES |

## Evidências mínimas

- conformance PromptPlan → PromptBundle e rejeição de texto livre segundo ADR-081;

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe a50671e91169

`contexts/ai/tests/test_prompt_bundle.py` usa marker `ai_conformance`,
Draft202012Validator + FormatChecker e Registry local, sem fetch remoto.
40 casos: fixtures próprias, schema compartilhado, 16 tipos, fallback fechado,
YAML seguro (tokens proibidos, duplicatas, datas string), escopo/imutabilidade,
lineage/outbox, golden JCS e conformance estrutural ADR-081 com rejeição de texto livre.
Não representa integração com compiler real. Autorização e existência de artifacts
continuam obrigações dos serviços; esta issue não cria runtime de execução.

Contagens: 2191→2206 linhas (+6 DELIVERY e +9 PHASE_F_ADMIN),
1000→1006 DELIVERY, 908→917 PHASE_F_ADMIN; EVIDENCE=283 inalterado.
Registry: 138→139 pela nova projeção de persistência. Seis gates inalterados.
Não há teste com contagem hardcoded adicional a corrigir; occurrence_dependencies.py
foi reconciliado com as linhas correntes. Resultados brutos/resumidos, hashes,
ambiente, comandos e limitações constam no review.json da ocorrência.
Gate 05: waiver do Owner, expiração A0_1_EXIT, solo-review antes da integração,
sem PASS e sem declaração de revisor independente.

## Resultado final

- Suite completa anterior preservada: 592 passed, 3 skipped, 241 subtests passed; não repetida nesta continuação.
- Comandos normativos executados diretamente: `make lint`, `make typecheck`, `make test`, `make doctor`: todos exit code 0. Doctor: 82/82.
- `.venv/bin/python -m pytest -q -m ai_conformance`: 40 passed, 555 deselected, exit code 0.
- Ambiente: Python 3.12.10, Node 24.18.0, pnpm 11.15.0, uv 0.11.29;
  `UV_CACHE_DIR=/tmp/found34-uv-cache`, `PNPM_CONFIG_STORE_DIR=/tmp/found34-pnpm-store`.
- Falha histórica do doctor resolvida apontando a uma cópia gravável do cache pnpm já preparado. `npm_config_store_dir` não era efetivo no pnpm 11. Nenhuma dependência, versão, lockfile ou check alterado.
- Resultados brutos, timestamps, hashes e exit codes constam nas últimas entradas de `commands` do review.json; falhas históricas permanecem preservadas.
- Gate 04 PASS; gate 05 permanece WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION, nunca PASS.
