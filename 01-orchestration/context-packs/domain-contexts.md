# Context pack — Bounded Contexts

## Leitura obrigatória

- `03-architecture/adrs/ADR-041-context-first-domain-driven-design.md`;
- `03-architecture/ddd/README.md`;
- matriz da issue em `10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`.

## Regras

1. Identifique contexto primário antes de alterar código.
2. Altere aggregates/tabelas somente no contexto owner.
3. Para colaboração, publique/consuma contrato ou evento; não importe internals.
4. Mantenha UI/API/workers como adapters.
5. Registre mudança de linguagem, owner ou fronteira por ADR.
