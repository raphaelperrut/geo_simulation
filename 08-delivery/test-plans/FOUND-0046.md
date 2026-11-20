# Plano de testes e critérios — FOUND-0046

- **Issue:** Definir convenções de logs estruturados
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

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0046-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/0` | `PASS_SELF_CHECK` |
| `AC-FOUND-0046-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/1` | `PASS_SELF_CHECK` |
| `AC-FOUND-0046-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/2` | `PASS_SELF_CHECK` |
| `AC-FOUND-0046-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/3` | `PASS` |
| `AC-FOUND-0046-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0046-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0046/A0.4/review.json#/criteria/5` | `PASS_SELF_CHECK` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0046@A0.4` | `IMPLEMENTATION_OWNER` | Padronizar campos, escopo, redaction e níveis. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Execução — tarefa vmpipe 94d61ed255a1

`contexts/processing/tests/test_log_redaction.py` usa o marker `contract_api` (o log estruturado é contrato público consumido pelas superfícies; API/Banco/Geo/IA = `CONSUMER`, nenhum `CONTRACT`) e cobre: corpus de segredos parametrizado (JWT, Bearer, `password=`, chave PEM privada, query params sensíveis, headers) sem vazamento no registro serializado; blocklist de headers; schema fechado deny-by-default (chave fora do allowlist é rejeitada); INFO/DEBUG sem dados de erro; exceção como tipo + código; `tenant_id` obrigatório e ausência de outro tenant no payload; `correlation_id` opaco (rejeita derivação de tenant, host e rota); invariantes frozen/`ValueError`; PROD rejeita DEBUG e a promoção DEBUG→PROD é barrada. `integration_database`, `geo` e `ai_conformance` são `N/A`.

A `PHASE_F_FILE_PLAN_MATRIX` tem 2.403 linhas de dados na versão atual e 2.395 na baseline `fc244ac`. A diferença de 8 linhas vem destas categorias.

- `DELIVERY` passou de 1.073 para 1.072. Saíram três destinos stale e entraram os dois arquivos de Processing.
- `PHASE_F_ADMIN` passou de 1.039 para 1.048. Entraram quatro matrizes de dependência e revisão, a própria matriz de planos, duas projeções de validação, o validador de contagens e sua atestação legada.
- `EVIDENCE` tem 283 linhas. A entrada da ocorrência passou de `PLANNED_NOT_CREATED` para `EXISTS`.

As categorias somam 1.072 + 1.048 + 283 = 2.403. A projeção final passou de 1.797 para 1.800 arquivos pelos dois arquivos Python e pelo `review.json`. O bundle também elevou o total de JSONs de 387 para 388. Os links do handoff para o plano e o bundle elevaram o total de links locais de 2.495 para 2.497.

## Resultado final

Os cinco comandos do GATE-04 saíram com código 0. O GATE-05 registra `WAIVED_BY_OWNER_SOLO_DEV` com expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`. Comandos, códigos de saída e resumos constam no `review.json` da ocorrência A0.4.
