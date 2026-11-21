# API Contract Governance v1

- **Status:** `APPROVED`
- **Versão normativa de governança:** `1.0.0`
- **ADR:** ADR-037

FastAPI/OpenAPI é a interface central. Endpoints usam `/api/v1`, IDs opacos, UTC, paginação consistente, erros versionados, autenticação OIDC e autorização server-side por tenant/organização/projeto/recurso. Mudança incompatível exige nova versão, teste de compatibilidade, changelog, migration de consumidores e aprovação arquitetural. Clientes web e GIS consomem contratos gerados; não acessam banco, fila ou storage diretamente.

O catálogo concreto de endpoints será fechado na Fase B. A ausência de requisito aprovado não autoriza inventar endpoint.

Existe um contrato OpenAPI 3.1 **estrutural** (`found_0051_definir_api_first_e_geracao_de_clientes.openapi.json`, FOUND-0051) com apenas componentes transversais: segurança OIDC/OAuth2 bearer, `Idempotency-Key`, `ETag`/`If-Match`, `application/problem+json`, paginação por cursor, RFC 3339/UTC e IDs opacos. Ele não contém paths de negócio; o catálogo de endpoints fecha na Fase B. SDK, gerador de clientes e compatibility checker permanecem `deferred`.

A fronteira do cliente GIS opcional (API/OGC/STAC via ACL/artefatos publicados, sem acesso privilegiado) está em `GIS-CLIENT-BOUNDARY.md` (FOUND-0052); este arquivo não a duplica.
