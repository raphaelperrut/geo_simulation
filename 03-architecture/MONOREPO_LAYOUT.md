# Layout normativo do monorepo — context-first

**Status:** `APPROVED` — ADR-011, alterado por ADR-041

## Layout normativo

A árvore abaixo descreve a forma normativa geral do monorepo; ela não é, por
si só, inventário de materialização. O estado factual corrente é definido
exclusivamente pelas seções “Materialização nesta baseline” e “Layout
planejado, não materializado”.

```text
apps/
  web/                       # composition root e adapters de apresentação
  api/                       # HTTP/SSE adapters; sem regra de negócio
  worker-cpu/                # adapters de execução CPU
  worker-gpu/                # adapters de execução GPU
contexts/
  identity/
  projects/
  catalog/
  raster/
  editing/
  segmentation/
  ai/
  storage/
  processing/
  <context>/                  # repeated for each of the ten contexts above
    domain/                  # entities, value objects, aggregates, domain services/events
    application/             # use cases, ports, UoW boundaries, process-facing DTOs
    adapters/                # persistence, HTTP bindings, queue/runtime/provider adapters
    contracts-public/        # producer-owned schemas/events; no internals
    tests/
platform/
  contracts-kernel/          # IDs/envelopes/primitives mínimos aprovados
  geo-primitives/            # CRS/bounds/affine estáveis, sem regra de contexto
  observability/
  security/
  test-harness/
infra/                       # compose, gateway, identity provider, otel, storage, CI/CD
migrations/
  identity/ projects/ catalog/ raster/ editing/
  segmentation/ ai/ storage/ processing/ analysis/
docs/
```

## Layout planejado, não materializado

| Path | Estado | Responsabilidade futura | Regra |
|---|---|---|---|
| `/tests/system/` | `PLANNED_NOT_CREATED` | FOUND-0009 — organização de testes por camada/package | não existe nesta baseline, não integra os roots atuais e sua criação exige autorização no file plan da FOUND controladora |

A FOUND-0003 apenas reconcilia o estado documental. Ela não cria, não autoriza
e não antecipa `/tests/system/`, `.gitkeep`, testes de sistema ou outra
estrutura pertencente à FOUND-0009. A FOUND-0010 permanece limitada ao harness
e aos testes arquiteturais explicitamente previstos no próprio file plan.

## Regras anti-monólito

- não existe pacote global `domain` ou `application`;
- cada contexto possui domínio e aplicação próprios;
- nenhum `utils.py`, `common.py`, `helpers.py` ou `shared-domain` sem owner e escopo explícitos;
- arquivo de produção tem alvo inferior a 400 linhas; função/método, inferior a 50; complexidade ciclomática máxima 10, salvo exceção revisada;
- domínio/aplicação de um contexto não importam outro contexto, apps ou adapters;
- contratos públicos vivem no producer context; consumidores geram/validam clients;
- migrations possuem owner por contexto e não escrevem schema alheio;
- apps são composition roots e podem compor vários contextos sem fundir seus modelos.

## Migração do desenho anterior

Os antigos pacotes horizontais `packages/domain`, `packages/application`, `raster-core`, `analysis-core` e `ai-backends` são substituídos por módulos internos dos respectivos contextos. Primitives realmente estáveis migram para `platform/geo-primitives`; o restante permanece encapsulado.

## Materialização nesta baseline

O conjunto materializado/current desta baseline é exclusivamente `contexts/`,
`apps/`, `platform/`, `infra/` e `migrations/`. `/tests/system/` não está
materializado e não pode ser usado como evidência de skeleton já criado. Esses
arquivos documentam ownership e gates; não representam implementação funcional
concluída.
