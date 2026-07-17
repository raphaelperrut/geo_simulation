# Domain-Driven Design — índice normativo

**Status:** `APPROVED`  
**Fase:** C — Domain-Driven Design  
**Data:** 2026-07-15  
**Decisão canônica:** ADR-041

Esta pasta define o desenho estratégico e tático que separa o produto por linguagem, regras, dados e ciclos de mudança. `UI`, `backend`, `workers`, `jobs`, bibliotecas geoespaciais, runtimes de IA e storage físico são mecanismos de entrega ou infraestrutura; não são, por si, Bounded Contexts.

## Bounded Contexts canônicos

Identity, Projects, Catalog, Raster, Editing, Segmentation, AI, Storage, Processing e Analysis.

## Ordem de leitura

1. `STRATEGIC_DESIGN.md`;
2. `BOUNDED_CONTEXTS.md`;
3. `CONTEXT_MAP.md`;
4. `UBIQUITOUS_LANGUAGE.md`;
5. `AGGREGATE_CATALOG.md`;
6. `DOMAIN_EVENTS.md`;
7. `COMMANDS_AND_USE_CASES.md`;
8. `PROCESS_MANAGERS.md`;
9. `CONTEXT_DATA_OWNERSHIP.md`;
10. `CONTEXT_DEPENDENCY_RULES.md`;
11. `BOUNDARY_CONFORMANCE_CHECKLIST.md`;
12. matrizes CSV desta pasta e de `10-audit/`.

## Regra de autoridade

Em conflito, prevalecem ADR-041, estes documentos, contratos públicos versionados e a matriz `10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`. Nenhum contexto pode escrever tabelas, alterar aggregates ou importar o domínio interno de outro contexto.
