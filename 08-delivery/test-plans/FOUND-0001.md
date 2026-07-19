# Plano de testes e critérios — FOUND-0001

- **Issue:** Materializar o layout normativo do monorepo
- **Status de execução:** `IN_PROGRESS`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo futuro, não materializado nem executado pela FOUND-0001; ownership de FOUND-0008.
- `make typecheck` — seletor normativo futuro, não materializado nem executado pela FOUND-0001; ownership de FOUND-0008.
- `make test` — seletor normativo futuro, não materializado nem executado pela FOUND-0001; ownership de FOUND-0009.

## Execução factual atual

- parse de TOML, JSON e YAML: `PASS`;
- validação estrutural de manifests e `CODEOWNERS`: `PASS`;
- interface mínima do `Makefile`: `PASS` — somente o target real `help`;
- suíte completa `10-audit/tests`: `PASS` — `57/57`;
- validadores das Fases A–G: `PASS`;
- final readiness em modo `--check`: `PASS`;
- setup, `doctor`, pins, lockfiles e toolchain executável: `NOT_EXECUTED` — ownership de FOUND-0008;
- lint, format e typecheck: `NOT_EXECUTED` — ownership de FOUND-0008;
- testes por camada: `NOT_EXECUTED` — ownership de FOUND-0009;
- `CODEX_REVIEW`: `COMPLETED`;
- `OWNER_REVIEW` e `OWNER_DEFERRED_REVIEW`: `NOT_EXECUTED` — sujeitos ao procedimento do gate;
- `HUMAN_INDEPENDENT_REVIEW`: `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` — assurance reduzida; não representa `PASS`;
- SRE/Operations: `NOT_ASSIGNED / NOT_EXECUTED`.

Os critérios técnicos aplicáveis foram verificados pela evidência da ocorrência. O waiver temporário não promove o critério de revisão humana independente para `PASS`, e a issue permanece `IN_PROGRESS` até Owner review, deferred re-review, PR, CI verde e merge.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0001-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-01.json` | `PASS` |
| `AC-FOUND-0001-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-02.json` | `PASS` |
| `AC-FOUND-0001-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-03.json` | `PASS` |
| `AC-FOUND-0001-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-04.json` | `PASS` |
| `AC-FOUND-0001-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-05.json` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0001-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/gates/AC-FOUND-0001-GATE-06.json` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0001@A0.1` | `IMPLEMENTATION_OWNER` | Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.
