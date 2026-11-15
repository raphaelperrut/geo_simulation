# Testes por camada e package

Owner: QA. Escopo: FOUND-0009@A0.1, fundação do monorepo, sem
funcionalidade de produto. A configuração vigente é o [pytest.ini](../pytest.ini);
os critérios e oráculos estão no [test plan](../08-delivery/test-plans/FOUND-0009.md).

## Marcadores Python

O pytest registra exatamente os seis marcadores abaixo e usa
`--strict-markers`: um marcador desconhecido causa erro de coleta.

| Marcador | Escopo | Seletor |
| --- | --- | --- |
| `unit` | Domínio, application e utilitários puros, sem I/O externo | `.venv/bin/python -m pytest -m unit` |
| `contract_api` | APIs públicas: schemas, fixtures e compatibilidade | `.venv/bin/python -m pytest -m contract_api` |
| `integration_database` | Persistência, migrations e isolamento por tenant | `.venv/bin/python -m pytest -m integration_database` |
| `geo` | Raster/geoespacial: CRS, grid e nodata | `.venv/bin/python -m pytest -m geo` |
| `ai_conformance` | Dataset versionado, scorecard e policy/lineage | `.venv/bin/python -m pytest -m ai_conformance` |
| `e2e` | Ponta a ponta e smoke de composition roots | `.venv/bin/python -m pytest -m e2e` |

Use `@pytest.mark.<marcador>` para declarar a camada. Conforme o test plan,
teste sem marcador ou com mais de um marcador de camada é finding de revisão;
`--strict-markers` sozinho não verifica essas duas condições. Registrar um
marcador não demonstra cobertura implementada.

## Seleção por package e coleta integral

Execute os comandos a partir da raiz. Para recortar um package, acrescente o
path real do arquivo/diretório de testes ou seu node ID ao seletor de camada;
não crie marcadores por package. Consulte os node IDs disponíveis com:

```sh
.venv/bin/python -m pytest --collect-only -q
```

A execução integral, sem filtro de camada, é:

```sh
.venv/bin/python -m pytest -q -rfE --continue-on-collection-errors
```

Os seletores por marcador são diagnósticos e não substituem a execução integral.
Uma seleção sem testes é lacuna de cobertura (pytest retorna 5), não PASS.
Registre skips e suas justificativas; não apresente mocks ou fixtures como
integração real.

## Perfis normativos e E2E TypeScript

Na baseline desta parte, o [Makefile](../Makefile) materializa `make lint`,
`make typecheck` e `make doctor`. O perfil normativo `make test` ainda não
possui alvo e permanece pendente de implementação na issue; o comando pytest
acima não comprova a existência desse alvo.

`playwright.config.ts` delimita a suíte E2E TypeScript em `tests/e2e`,
coletando somente arquivos `*.spec.ts`. A dependência `@playwright/test` e a
execução dessa suíte permanecem pendentes nesta baseline.
Embora a descrição de `e2e` no pytest.ini inclua Playwright conceitualmente,
pytest não coleta nem executa testes TypeScript. Não contabilize execução
Python como evidência de Playwright.

## Fronteiras e evidências

Siga a direção `presentation/adapters → application → domain` do
[ADR-012](../03-architecture/adrs/ADR-012-direcao-de-dependencias-e-arquitetura-hexagonal.md).
Ports pertencem ao núcleo consumidor; testes não autorizam imports de internals
ou escrita em schemas de outro contexto. Preserve tenant/organization/project
scope, autorização server-side, proveniência e imutabilidade aplicáveis.
Nenhum contrato específico é aplicável a esta issue, conforme sua
[ficha canônica](../08-delivery/issues/FOUND-0009.md).

Os seis gates `AC-FOUND-0009-GATE-01..06` exigem evidência por critério no
handoff: comando, ambiente, timestamp, exit code, resultados, hashes e
lineage/correlation. Os arquivos de gate em
`10-audit/evidence/FOUND-0009/gates/` são destinos planejados; este README não
os gera nem declara sua existência ou aprovação. A integração depende de
Tech Lead e QA independente; revisão do autor não satisfaz esse gate.
A criação deste guia não encerra a issue nem promove o sprint.

Rollback antes da integração: remover somente este README e restaurar as
células/documentos reconciliados nesta parte. Após integração: branch dedicada
e `git revert` revisado, preservando a evidência histórica.
