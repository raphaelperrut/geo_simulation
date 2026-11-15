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

## Validação da correção documental #27

- Conferir dois escopos independentes em `review.json#/rollback`: finalização documental restrita aos quatro paths do file plan, por `git revert` em branch e PR revisados, sem reverter automaticamente implementação ou file-state; implementação original pelo procedimento existente, com restauração de file-state da Fase F e todas as validações obrigatórias. Nenhum rollback é executado nesta correção.
- Executar a suíte `10-audit/tests`, validadores A–G, `validate_final_readiness.py --check` e `git diff --check`, além do comando de testes fornecido na tarefa vmpipe. Falha não é `PASS`.
- Preservar os comandos, hashes e resultados históricos da implementação; o cutoff dos artefatos em `review.json` é a finalização documental anterior à correção #27, não os bytes atuais dos documentos editados. O corpo e o hash de `functional_scope_check` permanecem inalterados e reproduzíveis contra os commits registrados.
- Conferir ausência de mudanças de implementação, manifests e matrizes históricas; preservar `DONE` / `CLOSED`, controles solo-review A0.1, `A0_1_EXIT`, `A0_EXIT` e restrições de piloto/produção.

### Resultado desta correção — 2026-11-15T19:40:58Z

Ambiente Linux, Python `3.12.10`, baseline `0763cfbaca24c6e4c6b11634eda1346830feeb81` + diff documental #27. Comandos da tarefa vmpipe: pytest `233 passed, 1 skipped, 241 subtests passed`; architecture unittest/boundaries, Ruff check/format, mypy strict, pnpm typecheck, doctor (`82/82`), registry sync `--check`, fases A–G, final readiness `--check` e roadmap unittest: `PASS`, exit code `0`. Audit: `python -m unittest discover -s 10-audit/tests -p 'test_*.py' -v`, `109` testes, exit `0`. Reprodução de `functional_scope_check` com `.venv/bin/python -` e verificação de `stdin_sha256`: `PASS`, exit `0`. `git diff --check`: exit `0`.

As tentativas iniciais via uv falharam com exit `2` por cache somente leitura; doctor falhou com exit `1` ao abrir o SQLite do store pnpm. Reexecuções passaram com `UV_CACHE_DIR=/tmp/vmpipe-3357415db863-uv` e, para doctor, `pnpm_config_store_dir=/tmp/vmpipe-3357415db863-pnpm` apontando para cópia do store existente. Nenhuma dependência foi adicionada. Estes resultados são da correção documental e não substituem os resultados históricos da implementação.
