# Plano de testes e critérios — FOUND-0012

- **Issue:** Criar templates de handoff e rollback fundacional
- **Status de execução:** `EXECUTED_LOCAL_PENDING_INDEPENDENT_REVIEW`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** resultados locais abaixo vêm de `10-audit/evidence/FOUND-0012/A0.1/review.json`; PASS local não substitui revisão independente.

## Perfis de execução previstos

- `make lint` — confirmado.
- `make typecheck` — confirmado.
- `make doctor` — confirmado.
- `make test` — materializado no `Makefile`: roda as suítes unittest do CI (`tools/architecture/tests` e `tools/roadmap_cutover`), sem pytest.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0012-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-01.json` | `PASS_LOCAL` |
| `AC-FOUND-0012-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-02.json` | `PASS_LOCAL` |
| `AC-FOUND-0012-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-03.json` | `PASS_LOCAL` |
| `AC-FOUND-0012-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-04.json` | `PASS_LOCAL` |
| `AC-FOUND-0012-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-05.json` | `NOT_EXECUTED` |
| `AC-FOUND-0012-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0012/gates/AC-FOUND-0012-GATE-06.json` | `PARTIAL` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0012@A0.1` | `IMPLEMENTATION_OWNER` | Exigir evidências, comandos, riscos e retorno em toda entrega. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Resultados reais (local)

- `make lint`, `make typecheck`, `make doctor` (82/82), `make test`: exit 0. `make test` = unittest arquitetura (88 OK) + roadmap_cutover (11 OK, 1 skipped).
- GATE-05: revisão independente (Tech Lead + QA + SRE/Operations) `NOT_EXECUTED`.
- GATE-06: `PARTIAL` — comandos, hashes e correlation em `review.json`; arquivos por gate em `gates/` não gerados porque o file plan não os exige. Mesmo status na issue e no `review.json`.
