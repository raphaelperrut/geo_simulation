# Plano de testes e critérios — FOUND-0006

- **Issue / ocorrência:** `FOUND-0006` / `FOUND-0006@A0.1`.
- **Status de execução:** `NOT_EXECUTED`.
- **Fonte canônica dos critérios:**
  `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`.
- **Evidence bundle futuro único:**
  `/10-audit/evidence/FOUND-0006/A0.1/review.json`.
- **Regra:** este documento planeja oráculos futuros; nenhum teste ou gate é
  promovido a `PASS` nesta remediação.

## Superfícies e comandos reais

| Perfil | Comando materializado | Finalidade |
|---|---|---|
| Registry check | `python 10-audit/sync_contract_registry.py --check` | manifesto, sources, projections e drift |
| Testes de audit | `python -m unittest discover -s 10-audit/tests -p "test_*.py" -v` | suíte canônica, incluindo `test_sync_contract_registry.py` |
| Testes de dependency checker | `python -m unittest discover -s tools/architecture/tests -p "test_*.py" -v` | unit tests dos boundaries |
| Dependency checker | `python tools/architecture/check_dependencies.py --root .` | direção de dependências e imports publicados |
| Lint | `corepack pnpm@11.15.0 run lint` | lint unificado existente |
| Format check | `corepack pnpm@11.15.0 run format-check` | formatação sem escrita |
| Typecheck | `corepack pnpm@11.15.0 run typecheck` | mypy strict e TypeScript noEmit |
| Modularity | `corepack pnpm@11.15.0 run modularity` | duplicidade, nomes genéricos e limites arquiteturais |
| Doctor | `corepack pnpm@11.15.0 run doctor` | conformance da toolchain |
| Phase F | `python 10-audit/validate_phase_f.py` | validação e writer canônico de `phase-f-validation.json`; diff deve permanecer vazio na implementação futura |
| Final Readiness | `python 10-audit/validate_final_readiness.py --check` | freshness e coerência A–G em read-only |
| Whitespace | `git diff --check` | integridade do diff |
| Escopo | `git diff --name-only <BASE_SHA>...HEAD` | somente paths autorizados |
| Árvore final | `git status --short --branch --untracked-files=all` | árvore limpa após o commit futuro |

`lint`, `format-check`, `typecheck`, `modularity` e `Doctor` são aplicáveis à
implementação Python e à integração administrativa. O workflow existente já
executa o registry check e os validators; nenhum workflow novo é planejado.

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

Os textos abaixo são preservados literalmente. Cada resultado futuro ocupa uma
entrada separada dentro do mesmo `review.json`.

| ID | Critério canônico | Testes/oráculos reais associados | Evidência futura | PASS | FAIL | NOT_EXECUTED |
|---|---|---|---|---|---|---|
| `AC-FOUND-0006-GATE-01` | não inventa requisito de produto ainda não aprovado na Fase B; | diff path-exact; issue/ADR/contratos; ausência de OpenAPI, cliente, gerador e runtime funcional | `review.json#/criteria/AC-FOUND-0006-GATE-01` | diff limitado e fronteira FOUND-0006×FOUND-0051 respeitada | capacidade/path não autorizado ou fonte conflitante | review de escopo não executado |
| `AC-FOUND-0006-GATE-02` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | manifesto preserva owner, source, versão, hash/lineage e consumers; registry não inverte authority | `review.json#/criteria/AC-FOUND-0006-GATE-02` | invariantes aplicáveis demonstradas; itens N/A justificados | perda/inversão de ownership, provenance, immutability ou scope aplicável | checks/review não executados |
| `AC-FOUND-0006-GATE-03` | não cria dependência circular, função redundante ou módulo genérico sem owner; | dependency checker, modularity, IDs/sources/projections únicos e ausência de package paralelo | `review.json#/criteria/AC-FOUND-0006-GATE-03` | todos os checkers e casos de duplicidade passam | ciclo, duplicata, owner inválido ou módulo genérico | suíte/checkers não executados |
| `AC-FOUND-0006-GATE-04` | lint/typecheck/test/doctor aplicáveis passam; | registry check; unittest audit/architecture; lint; format-check; typecheck; modularity; Doctor; Phase F; Final Readiness; `git diff --check` | `review.json#/criteria/AC-FOUND-0006-GATE-04` | todos os comandos aplicáveis retornam zero sem skip indevido | qualquer comando aplicável falha ou é omitido sem justificativa | um ou mais comandos ainda não executados |
| `AC-FOUND-0006-GATE-05` | revisão independente concluída; | autoria, automação, Codex review, Owner decision, waiver e human independent review separados | `review.json#/criteria/AC-FOUND-0006-GATE-05` | somente humano independente elegível aprova sem `BLOCKER/HIGH` | finding impeditivo ou declaração falsa de independência | `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED`; estado planejado no modo single-owner |
| `AC-FOUND-0006-GATE-06` | evidências anexadas ao handoff. | bundle parseável; comandos/exit codes/timestamps/hashes/lineage/findings/riscos/rollback; handoff aponta para o bundle | `review.json#/criteria/AC-FOUND-0006-GATE-06` | bundle único e handoff completos, reproduzíveis e vinculados aos seis IDs | evidência ausente, fragmentada, fabricada ou não reproduzível | bundle/handoff futuros ainda não produzidos |

Waiver nunca é `PASS`. `CODEX_REVIEW` e decisão do Owner não equivalem a
`HUMAN_INDEPENDENT_REVIEW`. `BLOCKER` ou `HIGH` aberto impede integração.

## Evidence model futuro

O bundle único deverá registrar, no mínimo:

- repository, branch, base SHA, head SHA, ambiente e timestamps;
- autoria e writer;
- comandos, argumentos, exit codes e resultados brutos/resumidos;
- arquivos alterados e hashes sem self-hash autorreferente;
- seis objetos de critério com `PASS`, `FAIL` ou `NOT_EXECUTED`;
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
