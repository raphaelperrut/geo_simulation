# Plano de testes e critérios — FOUND-0006

- **Issue / ocorrência:** `FOUND-0006` / `FOUND-0006@A0.1`.
- **Status de execução:** `FINAL_ASSURANCE_COMPLETE / OWNER_APPROVED_FOR_INTEGRATION`.
- **Fonte canônica dos critérios:**
  `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`.
- **Evidence bundle factual único:**
  `/10-audit/evidence/FOUND-0006/A0.1/review.json`.
- **Regra:** resultados técnicos, review Codex, re-review e decisão do Owner são
  registrados separadamente no bundle. `GATE-01..04=PASS` e `GATE-06=PASS`
  possuem evidência factual; `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`
  não equivale a revisão humana independente nem a `PASS`.

## Perfil implementado

- manifesto real com 120 fontes e 120 projeções registradas;
- `--check` read-only e modo de atualização com replace atômico;
- 20 testes focados cobrindo casos positivos, negativos, drift, direção,
  ownership, paths, cobertura, determinismo e fail-closed;
- Ruff lint, Ruff format-check e mypy continuam `LOCAL_REQUIRED` e
  `CURRENT_CI_COVERAGE=NOT_COVERED`;
- os resultados cumulativos estão registrados em
  `review.json#/tests/commands`; os critérios 01..04 e 06 estão em `PASS`, e o
  critério 05 registra o waiver do Owner com `formal_pass=false`.

## Superfícies e comandos reais

| Perfil | Comando materializado | Finalidade |
|---|---|---|
| Registry check | `python 10-audit/sync_contract_registry.py --check` | manifesto, sources, projections e drift |
| Testes de audit | `python -m unittest discover -s 10-audit/tests -p "test_*.py" -v` | suíte canônica, incluindo `test_sync_contract_registry.py` |
| Testes de dependency checker | `python -m unittest discover -s tools/architecture/tests -p "test_*.py" -v` | unit tests dos boundaries |
| Dependency checker | `python tools/architecture/check_dependencies.py --root .` | direção de dependências e imports publicados |
| Lint global complementar | `corepack pnpm@11.15.0 run lint` | superfícies globais configuradas; não cobre os dois arquivos da FOUND-0006 |
| Format check global complementar | `corepack pnpm@11.15.0 run format-check` | superfícies globais configuradas; não cobre os dois arquivos da FOUND-0006 |
| Typecheck global complementar | `corepack pnpm@11.15.0 run typecheck` | alvos Python/TypeScript configurados; não cobre os dois arquivos da FOUND-0006 |
| Modularity | `corepack pnpm@11.15.0 run modularity` | duplicidade, nomes genéricos e limites arquiteturais |
| Doctor | `corepack pnpm@11.15.0 run doctor` | conformance da toolchain |
| Phase F | `python 10-audit/validate_phase_f.py` | validação e writer canônico de `phase-f-validation.json`; segunda execução deve produzir bytes estáveis |
| Final Readiness | `python 10-audit/validate_final_readiness.py --check` | freshness e coerência A–G em read-only |
| Whitespace | `git diff --check` | integridade do diff |
| Escopo | `git diff --name-only <BASE_SHA>...HEAD` | somente paths autorizados |
| Árvore final | `git status --short --branch --untracked-files=all` | árvore limpa após o commit futuro |

Os checks globais, `modularity` e Doctor são complementares. Eles não substituem
as três verificações Python localizadas abaixo. O workflow existente executa o
registry check e os validators, mas não os três comandos diretos; nenhum
workflow novo é planejado.

## Verificações Python localizadas — RR-002

Os pins foram confirmados em `pyproject.toml`, `uv.lock`, `.python-version`,
`package.json` e Doctor: Python `3.12.10`, Ruff `0.15.22` e mypy `2.3.0`.
`uv run --no-sync` reutiliza o ambiente vigente sem sincronizar dependências,
instalar pacotes ou alterar manifests/locks. Os três comandos foram executados
com exit code `0`; em conjunto com review, re-review e decisão do Owner, essa
evidência suporta o `PASS` formal de `GATE-04`.

| Test ID | Objetivo e paths | Ferramenta/pin | Comando local executado | Esperado | Evidência | Requisito | CI atual |
|---|---|---|---|---|---|---|---|
| `TC-FOUND-0006-RUFF-LINT` | lint direto de `10-audit/sync_contract_registry.py` e `10-audit/tests/test_sync_contract_registry.py` | Ruff `0.15.22`; `pyproject.toml` + `uv.lock` + Doctor | `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff check 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py` | exit code `0` | `review.json#/tests/TC-FOUND-0006-RUFF-LINT` | `LOCAL_REQUIRED` | `NOT_COVERED` |
| `TC-FOUND-0006-RUFF-FORMAT` | format-check sem escrita dos mesmos dois paths | Ruff `0.15.22`; `pyproject.toml` + `uv.lock` + Doctor | `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff format --check 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py` | exit code `0` e nenhum diff | `review.json#/tests/TC-FOUND-0006-RUFF-FORMAT` | `LOCAL_REQUIRED` | `NOT_COVERED` |
| `TC-FOUND-0006-MYPY` | typecheck direto dos mesmos dois paths | mypy `2.3.0`; `pyproject.toml` + `uv.lock` + Doctor | `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python mypy --strict 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py` | exit code `0` | `review.json#/tests/TC-FOUND-0006-MYPY` | `LOCAL_REQUIRED` | `NOT_COVERED` |

`EXECUTION_REQUIREMENT=LOCAL_REQUIRED` e
`CURRENT_CI_COVERAGE=NOT_COVERED` aplicam-se às três linhas. Comando, versão,
ambiente, timestamp, exit code e resultado estão no bundle; sucesso de
`pnpm lint`, `pnpm format-check` ou `pnpm typecheck` não é evidência substituta.

## Testes do manifesto

- JSON válido e política/schema de manifesto satisfeita;
- ordenação determinística;
- IDs únicos;
- source paths existentes e repo-relative;
- owners, tipos, versões, formatos, status e consumers válidos;
- projection path válido quando declarado;
- distinção explícita entre artefato manual e derivado;
- rejeição fail-closed de campo desconhecido, campo obrigatório ausente e
  valor fora da política escolhida.

## Testes do registry

- manifesto sincronizado;
- source ausente;
- projection ausente;
- owner ausente ou divergente;
- ID, source ou projection duplicados;
- source e projection invertidos;
- path absoluto, não normalizado ou fora do repositório;
- ordenação instável;
- drift de bytes;
- contrato manual indevidamente alterado na projeção;
- manifesto divergente das sources ou de `/05-contracts/`;
- erro de leitura/parse e qualquer estado ambíguo falham fechados;
- modo `--check` não altera conteúdo rastreado.

## Testes de boundaries

- kernel não importa `contexts/`;
- kernel não importa application, adapters ou infrastructure;
- contexts não importam internals de outros contexts;
- consumers usam somente contratos publicados;
- nenhum package/módulo paralelo `shared`, `common`, `contracts-common`,
  `shared-models`, `utils`, `helpers` ou equivalente é introduzido.

## Critérios canônicos e oráculos

Os textos abaixo são preservados literalmente. Cada resultado formal ocupa uma
entrada separada dentro do mesmo `review.json`.

| ID | Critério canônico | Testes/oráculos reais associados | Evidência | PASS | FAIL | NOT_EXECUTED |
|---|---|---|---|---|---|---|
| `AC-FOUND-0006-GATE-01` | não inventa requisito de produto ainda não aprovado na Fase B; | diff path-exact; issue/ADR/contratos; ausência de OpenAPI, cliente, gerador e runtime funcional | `review.json#/criteria/AC-FOUND-0006-GATE-01` | diff limitado e fronteira FOUND-0006×FOUND-0051 respeitada | capacidade/path não autorizado ou fonte conflitante | author checks registrados; review formal de escopo não executado |
| `AC-FOUND-0006-GATE-02` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | manifesto preserva owner, source, versão, hash/lineage e consumers; registry não inverte authority | `review.json#/criteria/AC-FOUND-0006-GATE-02` | invariantes aplicáveis demonstradas; itens N/A justificados | perda/inversão de ownership, provenance, immutability ou scope aplicável | author checks registrados; review formal não executado |
| `AC-FOUND-0006-GATE-03` | não cria dependência circular, função redundante ou módulo genérico sem owner; | dependency checker, modularity, IDs/sources/projections únicos e ausência de package paralelo | `review.json#/criteria/AC-FOUND-0006-GATE-03` | todos os checkers e casos de duplicidade passam | ciclo, duplicata, owner inválido ou módulo genérico | suíte/checkers passaram como author checks; gate formal não executado |
| `AC-FOUND-0006-GATE-04` | lint/typecheck/test/doctor aplicáveis passam; | testes funcionais do registry; Ruff lint direto; Ruff format-check direto; mypy direto; checks globais aplicáveis; modularity; Doctor; Phase F; Final Readiness; `git diff --check` | `review.json#/criteria/AC-FOUND-0006-GATE-04` | todos os comandos cumulativos retornam zero, sem skip indevido, com evidência factual no bundle | qualquer comando aplicável falha, fica sem evidência ou é omitido sem justificativa | comandos passaram como author checks; gate formal não executado |
| `AC-FOUND-0006-GATE-05` | revisão independente concluída; | autoria, automação, Codex review, Owner decision, waiver e human independent review separados | `review.json#/criteria/AC-FOUND-0006-GATE-05` | somente humano independente elegível aprova sem `BLOCKER/HIGH` | finding impeditivo ou declaração falsa de independência | `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED`; estado planejado no modo single-owner |
| `AC-FOUND-0006-GATE-06` | evidências anexadas ao handoff. | bundle parseável; comandos/exit codes/timestamps/hashes/lineage/findings/riscos/rollback; handoff aponta para o bundle | `review.json#/criteria/AC-FOUND-0006-GATE-06` | bundle único e handoff completos, reproduzíveis e vinculados aos seis IDs | evidência ausente, fragmentada, fabricada ou não reproduzível | bundle de autoria produzido; review formal do handoff não executado |

Waiver nunca é `PASS`. `CODEX_REVIEW` e decisão do Owner não equivalem a
`HUMAN_INDEPENDENT_REVIEW`. `BLOCKER` ou `HIGH` aberto impede integração.

### Estado formal final

- `GATE-01=PASS`, `GATE-02=PASS`, `GATE-03=PASS` e `GATE-04=PASS` com os
  oráculos e resultados factuais registrados no bundle;
- `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`,
  `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED` e `formal_pass=false`;
- `GATE-06=PASS` após completar o bundle único, hashes, lineage, findings,
  handoff e rollback;
- `CODEX_REVIEW=EXECUTED`, `CODEX_REREVIEW=EXECUTED` e
  `OWNER_DECISION=APPROVE_IMPLEMENTATION_INTEGRATION` permanecem estados
  distintos do waiver e da revisão humana independente.

## Evidence model materializado

O bundle único registra:

- repository, branch, base SHA, head SHA, ambiente e timestamps;
- autoria e writer;
- comandos, argumentos, exit codes e resultados brutos/resumidos;
- arquivos alterados e hashes sem self-hash autorreferente;
- seis objetos de critério com `PASS`, `FAIL`, `NOT_EXECUTED` ou waiver explícito
  do Owner, sem converter waiver em `formal_pass`;
- automação, Codex review, decisão do Owner, eventual waiver e revisão humana
  independente em campos distintos;
- findings, limitações, riscos, pendências, handoff e rollback.

## Comandos removidos do plano anterior

- `make test`;
- `pnpm test`;
- `pnpm e2e`;
- `pytest -m contract_api`;
- `contracts-generate` e `contracts-generate --check`;
- compatibility checker de OpenAPI;
- import smoke de cliente.

Essas superfícies não estão materializadas para a FOUND-0006 remediada ou
pertencem à FOUND-0051/futuras issues produtoras.

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0006@A0.1` | `IMPLEMENTATION_OWNER` | Manifesto, boundaries, registry, sincronização, testes e evidência administrativa. | YES |
