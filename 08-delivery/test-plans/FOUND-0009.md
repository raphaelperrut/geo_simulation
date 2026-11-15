# Plano de testes e critérios — FOUND-0009

- **Issue:** Configurar testes por camada e package
- **Status de execução:** `NOT_EXECUTED`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.
- **Decisão do Owner:** a taxonomia do `/pytest.ini` é exatamente de seis marcadores — `unit`, `contract_api`, `integration_database`, `geo`, `ai_conformance` e `e2e`; o `/tests/README.md` deve refletir o `/pytest.ini` materializado.

## Perfis de execução previstos

Perfis normativos da ocorrência; devem ser materializados/confirmados durante a implementação.

- `make lint` — seletor normativo; Ruff seguido de ESLint, sem warnings.
- `make typecheck` — seletor normativo; mypy strict seguido de TypeScript `noEmit`.
- `make test` — seletor normativo da suíte integral, sem filtro de camada e sem skip não justificado; deve ser materializado/confirmado e resolver para a coleta completa do pytest.
- `pytest -m unit` — seletor normativo da camada `unit`.
- `pytest -m contract_api` — seletor normativo da camada `contract_api`.
- `pytest -m integration_database` — seletor normativo da camada `integration_database`.
- `pytest -m geo` — seletor normativo da camada `geo`.
- `pytest -m ai_conformance` — seletor normativo da camada `ai_conformance`.
- `pytest -m e2e` — seletor normativo da camada `e2e` no pytest.

## Taxonomia de marcadores

O `/pytest.ini` registra **exatamente seis** marcadores, sem sinônimos, aliases ou marcadores adicionais. A taxonomia separa por camada; o recorte por package usa path ou nó de teste, nunca um marcador novo.

| Marcador | Camada / escopo | Cobertura planejada | Seletor canônico |
|---|---|---|---|
| `unit` | domínio, application e utilitários puros | regras de domínio, use cases com ports falsos, property tests e testes rápidos sem I/O externo | `pytest -m unit` |
| `contract_api` | contratos públicos | schema, fixtures válidas e inválidas, compatibility diff e consumer tests | `pytest -m contract_api` |
| `integration_database` | adapters de persistência e migrations | repositórios, transações, isolamento por tenant e upgrade/downgrade | `pytest -m integration_database` |
| `geo` | raster/geoespacial | golden fixtures com CRS/grid/nodata, tolerâncias e casos de borda | `pytest -m geo` |
| `ai_conformance` | IA | dataset versionado, scorecard, avaliação cega e ausência de falha crítica de policy/lineage | `pytest -m ai_conformance` |
| `e2e` | composition roots e fluxos integrados | smoke e jornadas ponta a ponta com oráculos de release candidate | `pytest -m e2e` |

## Seleção por camada e por package

- A camada é declarada pelo marcador; o package é recortado pelo path do teste, por exemplo `pytest -m unit <path-do-package>` (path exato a confirmar na materialização), sem criar marcador por package.
- `make test` executa a suíte integral; os seletores `pytest -m <marcador>` são projeções de diagnóstico e não substituem a suíte integral.
- As invocações de verificação usam `--strict-markers`: marcador não registrado falha a coleta. Teste sem marcador, ou com mais de um marcador de camada, é finding de revisão e bloqueia o gate.
- O marcador `e2e` seleciona os testes Python de ponta a ponta/smoke. A suíte E2E TypeScript é delimitada pelo `/playwright.config.ts` e reporta na mesma camada, sem ser coletada pelo pytest.

## Matriz de verificação planejada

### Casos positivos

- o conjunto de marcadores registrados no `/pytest.ini` é exatamente `unit`, `contract_api`, `integration_database`, `geo`, `ai_conformance`, `e2e`;
- `pytest --collect-only` com `--strict-markers` retorna `0` e cada seletor `pytest -m <marcador>` coleta somente itens da camada correspondente;
- `make test` retorna `0` e cobre todas as camadas, sem skip não justificado;
- o `/tests/README.md` documenta os mesmos seis marcadores e os mesmos seletores do `/pytest.ini`.

### Casos negativos

- marcador fora da taxonomia é rejeitado por `--strict-markers`;
- teste sem marcador ou com dois marcadores de camada é reprovado na revisão do gate;
- marcador registrado sem nenhum item coletado é registrado como lacuna, não como `PASS`;
- suíte E2E TypeScript não é contabilizada como teste pytest.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0009-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-01.json` | `NOT_EXECUTED` |
| `AC-FOUND-0009-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-02.json` | `NOT_EXECUTED` |
| `AC-FOUND-0009-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-03.json` | `NOT_EXECUTED` |
| `AC-FOUND-0009-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-04.json` | `NOT_EXECUTED` |
| `AC-FOUND-0009-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-05.json` | `NOT_EXECUTED` |
| `AC-FOUND-0009-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0009/gates/AC-FOUND-0009-GATE-06.json` | `NOT_EXECUTED` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0009@A0.1` | `IMPLEMENTATION_OWNER` | Separar unit, contract, integration e E2E com marcadores claros. | YES |

## Evidências mínimas

- conjunto de marcadores registrados no `/pytest.ini` e comando usado para confirmá-lo;
- resultado bruto e resumo dos testes, incluindo a suíte integral de `make test` e a saída por marcador;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- justificativa de qualquer skip;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.
