# Immutable Execution Plan Specification v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/execution-plan.schema.json`](schemas/execution-plan.schema.json)
- **ADRs:** ADR-017, ADR-025, ADR-031 e ADR-081

O plano é um DAG acíclico e imutável que fixa operações, dependências, artefatos, PromptBundles, decisões de roteamento, manifests, recursos, fila, retry, cancelamento, snapshots de ProviderPolicy, quality gates e outputs esperados. Quality gates não podem chamar o router diretamente; qualquer replanejamento gera nova versão e novo hash.

Para edição planejada, o DAG referencia PlannerResult/hash e ordena:
interpretar/planejar → materializar máscara por `mask.segment.v1` → compilar
PromptPlan em PromptBundle → admitir e executar `image.edit.v1`. MaskPlan não
satisfaz input que exige Mask Artifact. O plano referencia capabilities, não
Kimi diretamente; `VISUAL_CONTEXT_REQUIRED` interrompe sua construção.

## Nota aditiva — ordem de materialização no Quick Edit (GEO-1203@1.9)

Sem mudança de versão normativa. Máscara (`UserMaskBackend`), compilação do `PromptBundle` e
roteamento (`EditRouter`) são preparação do job. O `ExecutionPlan` imutável
(`mask.segment.v1` → compilação do PromptBundle → `image.edit.v1`) é materializado somente
após a admissão do roteador e antes da edição de pixels, referenciando a decisão de
roteamento real (`routing_decision_id`) e os snapshots de política reais do PromptBundle.
Se o roteador recusar (ex.: `MANIFEST_EXECUTION_INELIGIBLE`), nenhum plano é emitido e a API
devolve a recusa tipada.
