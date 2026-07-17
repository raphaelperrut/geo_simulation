# Error Taxonomy Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **ADR:** ADR-035

Erros públicos possuem `error_code`, `category`, `message`, `retryable`, `correlation_id`, `details` sanitizados e `schema_version`. Categorias: `VALIDATION`, `AUTHENTICATION`, `AUTHORIZATION`, `POLICY`, `RESOURCE`, `GEOSPATIAL`, `AI_BACKEND`, `TIMEOUT`, `CANCELLED`, `CONFLICT`, `INTERNAL`.

Secrets, tokens, headers, caminhos locais e stack traces não são expostos nem persistidos em bundles de auditoria. Mapping entre exceção interna e erro público é testado e versionado.
