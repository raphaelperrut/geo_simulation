# Deterministic Routing Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/routing.schema.json`](schemas/routing.schema.json)
- **ADRs:** ADR-029, ADR-030 e ADR-081

O router primeiro elimina candidatos incompatíveis pelo Capability Registry, ModelManifest, ProviderPolicy, recursos, tenant e quality profile; depois aplica política determinística. Mesmas entradas e configuração produzem a mesma ordem e `decision_hash`.

Fallback não é oculto: a UI e auditoria exibem backend/modelo efetivos, motivo da troca e histórico. Backend experimental não substitui produção. Quality gate não chama o router; replanejamento cria novo ExecutionPlan. O número de fallbacks é limitado.

O limite de fallback é parte do PromptBundle e da decisão de roteamento, nunca configuração implícita do worker.

Planning, segmentação e pixel execution são decisões de admissão separadas.
Qwen só é elegível para `image.edit.v1` após PlannerResult, policy, capability,
schema, Mask Artifact e PromptBundle válidos. Troca de planner, segmentador ou
editor permanece explícita na decisão e no lineage.
