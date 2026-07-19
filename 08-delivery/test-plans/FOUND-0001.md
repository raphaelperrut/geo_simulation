# Plano de testes e critérios — FOUND-0001

- **Issue:** Materializar o layout normativo do monorepo
- **Status de execução:** `DONE`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos e registra os resultados factuais da ocorrência integrada; a fonte de evidência é o `review.json` agregado.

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
- `OWNER_REVIEW`: `COMPLETED / APPROVED_FOR_CI`;
- `OWNER_DEFERRED_REVIEW`: `COMPLETED / APPROVED_FOR_MERGE`;
- `HUMAN_INDEPENDENT_REVIEW`: `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` — assurance reduzida; não representa `PASS`;
- SRE/Operations: `NOT_ASSIGNED / NOT_EXECUTED`.

Os critérios técnicos aplicáveis foram verificados pela evidência da ocorrência. O waiver temporário não promove o critério de revisão humana independente para `PASS`. A issue está `DONE` após Owner review, deferred Owner re-review, push, PR `#25`, CI `GREEN` e integração no commit `c63ca81ea86e2473b839db930e170fcaa533f60e`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência agregada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0001-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-01` | `PASS` |
| `AC-FOUND-0001-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-02` | `PASS` |
| `AC-FOUND-0001-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-03` | `PASS` |
| `AC-FOUND-0001-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-04` | `PASS` |
| `AC-FOUND-0001-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-05` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0001-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria/AC-FOUND-0001-GATE-06` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0001@A0.1` | `IMPLEMENTATION_OWNER` | Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. | YES |

## Evidências mínimas

Todos os itens aplicáveis estão agregados em `/10-audit/evidence/FOUND-0001/A0.1/review.json`:

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- hashes aplicáveis;
- contratos e migrations `UNCHANGED`;
- reviews, waiver, riscos e rollback;
- vínculo inequívoco com cada `criterion_id`;
- comando versionado, corpo exato e hash do `functional_scope_check`.

`A0_EXIT` permanece `NOT_EXECUTED`; piloto e produção permanecem `NO_GO_CURRENTLY`.
