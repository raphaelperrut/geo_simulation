# AI Capability Registry v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/capability-registry.schema.json`](schemas/capability-registry.schema.json)
- **ADR:** ADR-029

Cada backend/modelo publica capabilities versionadas: `supported_operations`, `supported_modalities`, `supports_mask`, `supports_scribble`, `supports_reference_images`, `maximum_pixels`, `required_vram_mb`, `supported_dtypes`, `license_status`, `production_status`, `quality_profile` e `timeout_profile`.

O registry é filtrado por política da fonte, tenant, recurso disponível, custo e deadline antes da decisão de roteamento.
