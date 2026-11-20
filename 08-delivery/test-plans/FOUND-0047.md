# Plano de testes e critérios — FOUND-0047

- **Issue:** Definir métricas e traces ponta a ponta
- **Status de execução:** `EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; registra resultados factuais; waiver não equivale a PASS.

## Perfis de execução

- `make lint` — executado nesta tarefa; resultado bruto em `review.json`.
- `make typecheck` — executado nesta tarefa; resultado bruto em `review.json`.
- `make doctor` — executado nesta tarefa; resultado bruto em `review.json`.
- `make test` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m contract_api` — executado nesta tarefa; resultado bruto em `review.json`.
- `pytest -m integration_database`, `pytest -m geo`, `pytest -m ai_conformance` — `N/A`: seletores aspiracionais; a issue não usa banco, geo nem IA e não os marca.
- `pnpm test`, `pnpm e2e` — `N/A`: sem código frontend.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0047-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0047-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0047-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0047-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0047-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0047-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0047/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0047@A0.4` | `IMPLEMENTATION_OWNER` | Propagar IDs de workflow/operação/job/tentativa e tenant. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe e7232154f23e

`contexts/processing/tests/test_tracing_metrics.py` usa o marker `contract_api` (a convenção de propagação é contrato público consumido pelas superfícies; API/Banco/Frontend/Geo/IA = `CONSUMER`, nenhum `CONTRACT`) e cobre: propagação de workflow/operação/job/tentativa e tenant pela hierarquia e ida e volta pelo carrier; contexto raiz herdando tenant e correlação do envelope; `tenant_id` obrigatório e imutável; carrier de outro tenant rejeitado; schema de carrier fechado (deny-by-default); id interno exige os externos; ids opacos e `correlation_id` não derivado do tenant; rótulos de métrica fechados com `tenant_id` obrigatório e sem `job_id`/`attempt_id`; nomes, unidades e valores de métricas; invariantes frozen. São 13 testes novos.

Contagens recalculadas dos arquivos reais:

- `contract_api` passou de 118 (FOUND-0046) para 131 selecionados: +13 testes de `test_tracing_metrics.py`; 820 desmarcados.
- `PHASE_F_FILE_PLAN_MATRIX`: 2.438 linhas de dados (baseline 2.427, +11). `PHASE_F_ADMIN` 1.074 → 1.085 (+11 linhas de ampliação desta issue: 3 documentos já planejados continuam e entram 11 arquivos de 10-audit, incluindo o próprio file plan e o teste ajustado). `DELIVERY` fica em 1.070 (3 destinos stale saem, 3 de Processing entram). `EVIDENCE` fica em 283.
- Registro de colisões: 69 → 68 (`FCR-045`, `/platform/observability/metrics.py`, deixou de ser compartilhado com GEO-2602). `duplicate_delivery_paths` 69 → 68 pelo mesmo motivo.
- Projeção final: `repository_files` 1.811 → 1.814 (+3 conforme `validate_final_readiness.py --update`, que conta arquivos rastreados pelo Git; os quatro arquivos novos ainda não estão versionados nesta tarefa) e `markdown_links_checked` 2.504 → 2.506 (+2 links do handoff).

## Resultado final

Os cinco comandos do GATE-04 saíram com código 0. O GATE-05 registra `WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`. Comandos, códigos de saída e resumos constam no `review.json` da ocorrência A0.4.
