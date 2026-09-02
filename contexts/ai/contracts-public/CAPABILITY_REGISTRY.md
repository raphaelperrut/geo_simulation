# AI Capability Registry v1.1

- **Status:** `APPROVED`
- **Versão normativa:** `1.1.0`
- **JSON Schema:** [`schemas/capability-registry.schema.json`](schemas/capability-registry.schema.json)
- **ADR:** ADR-029

Cada backend/modelo publica capabilities versionadas: `supported_operations`, `supported_modalities`, `supports_mask`, `supports_scribble`, `supports_reference_images`, `maximum_pixels`, `required_vram_mb`, `supported_dtypes`, `license_status`, `production_status`, `quality_profile` e `timeout_profile`.

O registry é filtrado por política da fonte, tenant, recurso disponível, custo e deadline antes da decisão de roteamento.

Capabilities estáveis: `edit.intent.interpret.v1`, `edit.plan.generate.v1`,
`mask.plan.generate.v1`, `prompt.plan.generate.v1`, `mask.segment.v1` e
`image.edit.v1`. IDs não contêm modelos. Modalidade oficial do modelo não amplia
a do runtime: o candidato `kimi-k3-in-c` só pode publicar
`TEXT`/`STRUCTURED_CONTEXT` enquanto o upstream não suportar entrada visual.
