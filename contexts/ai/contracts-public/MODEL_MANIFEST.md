# Immutable Model Manifest Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/model-manifest.schema.json`](schemas/model-manifest.schema.json)
- **ADR:** ADR-033

Campos obrigatórios: `provider`, `model_id`, `revision`, `checkpoint_hash`, `license`, `framework_version`, `torch_version`, `cuda_version`, `dtype`, `minimum_vram`, `tested_hardware` e `status`, além de limitações e benchmark. Tags `latest`, `main` ou equivalentes são proibidas em execução automática.
