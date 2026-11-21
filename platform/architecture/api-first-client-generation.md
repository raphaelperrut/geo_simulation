# API-first e geração de clientes — decisão estrutural (FOUND-0051)

- **Owner:** PLATFORM (adapters/governança; não é Bounded Context)
- **ADR:** ADR-037, ADR-048 · **Dependência:** FOUND-0006
- **Contrato:** `platform/contracts-kernel/contracts-public/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json` (OpenAPI 3.1, sem `paths`)

## Decisão

Fixar apenas componentes transversais: `securitySchemes` OIDC/OAuth2 bearer (JWT), `Idempotency-Key` (POST/PUT/PATCH), `ETag`/`If-Match`, erro `application/problem+json` com `type` versionado e `detail` sanitizado, paginação por cursor, UTC/RFC 3339, IDs opacos e base `/api/v1` com SemVer. Autorização é server-side (tenant → organização → projeto → recurso); clientes não decidem acesso nem acessam banco, fila ou bucket. Nenhum endpoint de negócio é criado: o catálogo concreto fecha na Fase B (`05-contracts/API.md`).

## Inventário de itens adiados

| Item | Estado | Motivo |
|---|---|---|
| Catálogo de endpoints | `deferred` (Fase B) | sem requisito aprovado |
| SDK / clientes gerados | `deferred` | depende do catálogo |
| Gerador de clientes | `deferred` | coerente com FOUND-0006 |
| Compatibility checker | `deferred` | depende do catálogo |
| Projeção TypeScript em `/apps/web/src/contracts` | não criada | consumidor frontend, read-only nesta issue |

## Limitação do compatibility gate

O gate de compatibilidade é apenas **especificável**: sem catálogo de endpoints não há diff de contrato a exercitar. Esta issue define a regra (mudança incompatível → nova major, teste de compatibilidade, changelog, migration de consumidores, aprovação arquitetural) mas não a executa. Ele passa a ser exercitável quando a Fase B publicar o catálogo.

## Rollback

Remover o arquivo OpenAPI, a entrada `platform-found-0051-…` do manifesto e a projeção em `05-contracts`, o teste e este documento; reverter a frase em `API.md`; rodar `sync_contract_registry.py` e `make audit-sync`. Sem migration nem consumidor afetado.
