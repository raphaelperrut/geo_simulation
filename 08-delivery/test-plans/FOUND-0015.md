# Plano de testes e critérios — FOUND-0015

- **Issue:** Definir schema base multi-tenant
- **Status de execução:** `EXECUTED_WITH_ENVIRONMENT_LIMITATIONS`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m integration_database` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0015-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-01.json` | `NOT_EXECUTED` |
| `AC-FOUND-0015-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-02.json` | `NOT_EXECUTED` |
| `AC-FOUND-0015-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-03.json` | `NOT_EXECUTED` |
| `AC-FOUND-0015-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-04.json` | `NOT_EXECUTED` |
| `AC-FOUND-0015-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-05.json` | `NOT_EXECUTED` |
| `AC-FOUND-0015-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0015/gates/AC-FOUND-0015-GATE-06.json` | `NOT_EXECUTED` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0015@A0.2` | `IMPLEMENTATION_OWNER` | Projetar tenant, organization, membership e project scopes desde a primeira migration. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 061600b5e840

Fonte: issue #83 e decisões do Owner de 2026-11-16; projeto é ID opaco.
Resultados reais, comandos, timestamps e exit codes: `../../10-audit/evidence/FOUND-0015/A0.2/review.json`.

- Testes locais: `.venv/bin/python -m pytest -q contexts/identity/tests/test_tenancy.py`.
- Banco real: `.venv/bin/python -m pytest -m integration_database -q`;
  requer psql e IDENTITY_TEST_DATABASE_URL apontando para PostgreSQL descartável
  vazio; sem esses recursos, SKIPPED/NOT_EXECUTED, nunca integração PASS.
- Checks: make lint, make typecheck, make test, make doctor; suíte CI fornecida.
- Novos arquivos Python: ruff check/format e mypy do domínio explicitamente,
  pois seletores do Makefile não cobrem todo Python do contexto.
- GATE-01: revisão do diff contra fontes e decisão do Owner.
- GATE-02: registros imutáveis, intervalos de membership e FKs tenant-scoped;
  teste PostgreSQL pendente quando ambiente indisponível.
- GATE-03: architecture checker e suíte architecture.
- GATE-04: NOT_PASS_ENVIRONMENT se doctor falhar só em lock:pnpm-official-offline;
  não converter skip de banco em PASS.
- GATE-05: WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION, expiração A0_1_EXIT,
  nunca PASS; writer não é reviewer independente.
- GATE-06: handoff na issue, hashes e lineage no review.json.

As linhas de evidência planejada acima são históricas; o bundle desta ocorrência
é review.json, sem alegar a existência dos arquivos por gate não gerados.
