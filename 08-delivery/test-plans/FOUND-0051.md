# Plano de testes e critérios — FOUND-0051

- **Issue:** Definir API-first e geração de clientes
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução previstos

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m contract_api` — executado nesta tarefa; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa (GATE-04); resultado bruto em `review.json`.
- `pnpm test` / `pnpm e2e` — não aplicáveis: nenhum código de consumidor frontend foi escrito (read-only).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0051-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/0` | `PASS` |
| `AC-FOUND-0051-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/1` | `PASS` |
| `AC-FOUND-0051-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/2` | `PASS` |
| `AC-FOUND-0051-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0051-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0051-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0051/A0.4/review.json#/criteria/5` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0051@A0.4` | `IMPLEMENTATION_OWNER` | Fixar versionamento, OpenAPI e compatibilidade de clientes. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 8b16dd259bf4

Seletor `pytest -m contract_api platform/contracts-kernel/tests` (21 testes, em `platform/contracts-kernel/tests/test_api_first_openapi.py`): estrutura sem paths, SemVer/base `/api/v1`, securitySchemes só OIDC/bearer JWT, `Idempotency-Key`/`ETag`/`If-Match`, paginação por cursor, envelope `problem+json` válido, 5 exemplos inválidos + 1 sem campo obrigatório, 7 casos de primitivos (IDs opacos, RFC 3339 UTC, cursor), ausência de segredo/URL interna e registro no manifesto.

Limitação: o compatibility gate é só especificável; sem catálogo de endpoints (Fase B) não é exercitável. SDK, gerador e checker ficam `deferred`.

Contagens: ver `review.json#/count_changes` (recalculadas dos arquivos reais após `make audit-sync`).

GATE-05 = `WAIVED_BY_OWNER_SOLO_DEV` (ADR-084; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`).
