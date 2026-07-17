# Provider Policy Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/provider-policy.schema.json`](schemas/provider-policy.schema.json)
- **ADRs:** ADR-009, ADR-015 e ADR-024

## Capacidades executáveis

Cada política declara `can_view`, `can_cache_temporarily`, `can_persist_source_pixels`, `can_use_for_inference`, `can_create_derivative`, `can_export_composite`, `can_export_source_pixels`, `maximum_cache_ttl`, `required_attribution` e `required_attestation`.

O policy engine bloqueia a operação quando a capacidade é falsa, independentemente do aceite do usuário. `LicenseAttestation` é evidência adicional, não concessão de direito.

## Baseline Google Satellite

Até validação jurídica específica por operação, Google Satellite é `can_view=true` e todas as capacidades de retenção, inferência, derivação e exportação permanecem falsas. Nenhum cache persistente, mosaico, derivado ou exportação de pixels-fonte é permitido por simples attestation.
