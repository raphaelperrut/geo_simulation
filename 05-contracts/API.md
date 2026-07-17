# API Contract Governance v1

- **Status:** `APPROVED`
- **Versão normativa de governança:** `1.0.0`
- **ADR:** ADR-037

FastAPI/OpenAPI é a interface central. Endpoints usam `/api/v1`, IDs opacos, UTC, paginação consistente, erros versionados, autenticação OIDC e autorização server-side por tenant/organização/projeto/recurso. Mudança incompatível exige nova versão, teste de compatibilidade, changelog, migration de consumidores e aprovação arquitetural. Clientes web e GIS consomem contratos gerados; não acessam banco, fila ou storage diretamente.

O catálogo concreto de endpoints será fechado na Fase B. A ausência de requisito aprovado não autoriza inventar endpoint.
