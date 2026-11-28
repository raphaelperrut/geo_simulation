# AI Capability Registry v1.2

- **Status:** `APPROVED`
- **Versão normativa:** `1.2.0`
- **JSON Schema:** [`schemas/capability-registry.schema.json`](schemas/capability-registry.schema.json)
- **ADR:** ADR-029
- **Domain Contract (FOUND-0038):** [`found_0038_materializar_capability_registry.json`](found_0038_materializar_capability_registry.json) — coleção de capabilities (por `$ref` ao schema compartilhado) e semântica de filtro/consulta: `license_status`, `production_status`, `required_vram_mb`, `maximum_pixels`, `supported_modalities` e `tenant_allowlist`; `EXPERIMENTAL` é publicável e excluído do roteamento produtivo; modalidades publicadas ⊆ runtime (ADR-081).
- **Persistence Binding (FOUND-0038):** [`found_0038_materializar_capability_registry_persistence.json`](found_0038_materializar_capability_registry_persistence.json) — reusa o schema por `$ref` e adiciona envelope de Artifact, lineage e outbox metadata-only. Registros publicados em `1.1.0` continuam aceitos.

Cada backend/modelo publica capabilities versionadas: `supported_operations`, `supported_modalities`, `supports_mask`, `supports_scribble`, `supports_reference_images`, `maximum_pixels`, `required_vram_mb`, `supported_dtypes`, `license_status`, `production_status`, `quality_profile` e `timeout_profile`.

O servidor aplica autorização e os filtros de operação, licença, status de produção, VRAM, pixels, modalidades e tenant antes de resolver o binding. Uma `tenant_allowlist` vazia deixa a capability aberta a todos os tenants que passem a autorização server-side. Publicar uma capability destinada a poucos tenants com a lista vazia é um risco residual de exposição e deve ser identificado na revisão da publicação.

Capabilities estáveis: `edit.intent.interpret.v1`, `edit.plan.generate.v1`,
`mask.plan.generate.v1`, `prompt.plan.generate.v1`, `mask.segment.v1`,
`image.edit.v1` e `vector.vectorize.v1`. IDs não contêm modelos. Modalidade oficial do modelo não amplia
a do runtime: o candidato `kimi-k3-in-c` só pode publicar
`TEXT`/`STRUCTURED_CONTEXT` enquanto o upstream não suportar entrada visual.

O [catálogo AI Backend](AI_BACKEND.md#11-catálogo-de-descritores) associa `image.edit.v1` a `ImageEditBackend`, `mask.segment.v1` a `SegmentationBackend`, `edit.intent.interpret.v1` a `AnalysisBackend` e `vector.vectorize.v1` a `VectorizationBackend`. A operação de vetorização exige a versão `1.2.0` e passa pelos mesmos filtros das demais operações. As declarações DATA `RasterRepository` e `TileProvider` ficam fora do registry de modelos.
