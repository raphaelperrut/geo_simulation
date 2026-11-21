# GIS-CLIENT-BOUNDARY — Fronteira do cliente GIS opcional

- **Contrato:** `PublicContract` · **Versão:** 1.0.0 · **Owner:** PLATFORM · **Issue:** FOUND-0052
- **Referências normativas (não reespecificadas aqui):** ADR-040 (cliente GIS opcional), ADR-069 (STAC/OGC e Anti-Corruption Layer), ADR-037 (API-first), `API.md`.
- **Fora de escopo:** OIDC e autorização server-side (FOUND-0051 / `API.md`); catálogo de endpoints (Fase B). Este contrato não cria endpoint de negócio.

## Princípio

Um cliente GIS (QGIS ou outro) é **opcional** e consome apenas superfícies publicadas. Não é canal privilegiado: respeita os mesmos scopes, rate limits, policy gates e auditoria de qualquer outro cliente (ADR-040).

## Superfícies permitidas

| Superfície | Uso pelo cliente GIS | Observação |
|---|---|---|
| API `/api/v1` | leitura conforme contrato publicado | autenticação OIDC e autorização server-side por tenant/organização/projeto/recurso (`API.md`) |
| OGC WMS / WMTS / WFS | consumo de camadas publicadas | somente leitura; filtros em allowlist |
| STAC | descoberta de fontes externas | sempre via Anti-Corruption Layer no Remote Source Gateway (ADR-069) |
| Artefatos publicados | download de exportações publicadas | formato de exportação não cria acesso privilegiado |

## Proibições

O cliente GIS não possui, e este contrato não registra, nenhum(a):

- acesso direto a banco de dados;
- acesso direto a fila ou barramento de mensagens;
- acesso direto a bucket/object storage;
- credencial privilegiada, segredo ou endpoint interno;
- ID interno; somente IDs opacos expostos pela API.

Respostas ao cliente não contêm stack trace nem segredo.

## Regras de fronteira

1. **Descoberta ≠ ingestão.** Descobrir um recurso externo (STAC/OGC) não o ingere nem o torna dado do núcleo.
2. **Modelo externo sem write ownership.** Modelos externos permanecem traduzidos na ACL; não ganham ownership de escrita.
3. **URL descoberta** passa por validação SSRF/policy server-side antes de qualquer resolução.
4. **`external_id`** é sempre namespaced (`external:<provider>:<id>`); nunca ID interno sem namespace.
5. **Conteúdo externo é dado, nunca instrução.** Mudança é detectada por ETag, last-modified ou hash.
6. **Autorização read-only** é decidida server-side; o cliente não toma decisão de acesso.
7. **Publicação própria** de STAC/OGC é capability separada, nunca implícita no consumo.
8. **Habilitar ou desabilitar o cliente GIS não toca o núcleo** nem expande permissões.

## Migração e rollback

Documento sem runtime nem dados. Rollback: reverter este arquivo, sua projeção em `05-contracts/`, a entrada no manifesto e rodar `sync_contract_registry.py` e `make audit-sync`. Mudança material exige ADR sucessor.
