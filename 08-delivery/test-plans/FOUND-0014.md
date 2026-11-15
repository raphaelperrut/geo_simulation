# Plano de testes e critérios — FOUND-0014

- **Issue:** Executar review independente da fundação modular
- **Status de execução:** `EXECUTED_WITH_ENVIRONMENT_LIMITATION`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; resultados factuais desta execução estão abaixo e no bundle, sem aprovação humana independente.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0014-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `PASS_AGENT_REVIEW` |
| `AC-FOUND-0014-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `PASS_AGENT_REVIEW` |
| `AC-FOUND-0014-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `PASS_AGENT_REVIEW` |
| `AC-FOUND-0014-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `NOT_PASS_ENVIRONMENT` |
| `AC-FOUND-0014-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Waiver explícito do Owner: WAIVED_BY_OWNER_FOR_A0_1, nunca PASS; expiração A0_1_EXIT; solo-review preservado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `WAIVED_BY_OWNER_FOR_A0_1` |
| `AC-FOUND-0014-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | `PASS_AGENT_REVIEW` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0014@A0.1` | `VALIDATION_OWNER` | Emitir gate PASS/FAIL antes de A0.2 e A0.3. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução factual

Comandos exatos, ambiente, timestamps, exits e logs integrais das tentativas estão em `10-audit/evidence/FOUND-0014/A0.1/review.json`. Executada a suíte fornecida pelo Owner (pytest e nove verificações), sem instalação de pacotes. Cache UV_CACHE_DIR=/tmp/found-uv-cache para evitar cache global read-only. GATE-04=NOT_PASS_ENVIRONMENT: doctor exit 1 apenas em lock:pnpm-official-offline. Validators A–G e final readiness têm registros individuais no bundle, sem inferir execução de comando interrompido.

A matriz F exige execution_status=NOT_EXECUTED para todas as linhas (validate_phase_f.py); não aceita WAIVED nem NOT_PASS_ENVIRONMENT. Esse campo representa planejamento, não resultado factual. canonical_oracle e planned_evidence apontam para os resultados acima, e o bundle é o registro de execução. Contratos/migrations: N/A conforme issue.
