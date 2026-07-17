# Immutable Execution Plan Specification v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/execution-plan.schema.json`](schemas/execution-plan.schema.json)
- **ADRs:** ADR-017, ADR-025 e ADR-031

O plano é um DAG acíclico e imutável que fixa operações, dependências, artefatos, PromptBundles, decisões de roteamento, manifests, recursos, fila, retry, cancelamento, snapshots de ProviderPolicy, quality gates e outputs esperados. Quality gates não podem chamar o router diretamente; qualquer replanejamento gera nova versão e novo hash.
