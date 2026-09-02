# Immutable Model Manifest Contract v2

- **Status:** `APPROVED`
- **Versão normativa:** `2.0.0`
- **JSON Schema:** [`schemas/model-manifest.schema.json`](schemas/model-manifest.schema.json)
- **ADRs:** ADR-033, ADR-081

Campos obrigatórios incluem upstream/model, checkpoint revision/hash, licença do
modelo e do runtime, engine/revision, requisitos de plataforma, precisão,
storage footprint, memory preset, context limits, capability maturity,
benchmark, limitações e fallback policy. Tags móveis são proibidas.

O fixture de `kimi-k3-in-c` distingue o Kimi K3 oficial multimodal do runtime
textual/local. O SHA-256 agregado ainda não verificado impede execução apesar da
revisão imutável registrada. O backend permanece `EXPERIMENTAL` até benchmark
real do projeto cobrir latência, throughput, RAM, storage, cold start e custo.

O estado é fail-closed: `VERIFIED` exige SHA-256 factual não nulo;
`execution_eligible=true` exige cumulativamente hash verificado e benchmark
`PROJECT_VERIFIED` com `promotion_eligible=true`. `UNVERIFIED` exige hash nulo,
execução inelegível e proíbe alegação de benchmark verificado pelo projeto.
