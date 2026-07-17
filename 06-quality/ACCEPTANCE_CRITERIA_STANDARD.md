# Padrão de critérios de aceite — Fase B

Todo critério deve ser **atômico, observável, determinístico e rastreável**.

## Oráculos admitidos

- teste unitário/integration/E2E;
- contract/schema test com fixture válida e inválida;
- benchmark quantitativo reproduzível;
- inspeção de Artifact/hash/lineage/audit;
- revisão humana registrada para semântica visual;
- prova de rollback/restore/replay.

## Interpretação dos critérios herdados

- “Issues atendidas”: todos os checkboxes funcionais e emendas possuem evidência;
- “Testes passam”: comandos do sprint + testes afetados, sem skip não justificado;
- “Docs/contratos atualizados”: diff e versionamento/changelog quando aplicável;
- “Artefatos/logs rastreáveis”: ids, hashes, lineage e correlation ids verificáveis;
- “Commit próprio e rollback possível”: mudança isolada, revisão e procedimento testado/documentado.

Termos vagos são avaliados pela NFR baseline. Ausência de oráculo bloqueia `DONE`, mas não autoriza inventar comportamento.


## Matriz normativa critério por critério

A matriz `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv` é a fonte de rastreabilidade para todos os itens funcionais e gates de aceite. Ela distingue:

- `FUNCTIONAL_REQUIREMENT`: requisito atômico extraído do escopo verificável da issue;
- `ISSUE_GATE`: gate agregado da issue, cujo oráculo referencia requisitos atômicos, comandos ou evidências;
- `SPRINT_GATE`: gate agregado do sprint, aplicado após integração.

Checklists agregados como “Issues atendidas” não são tratados como requisitos atômicos autônomos. Eles são aliases de gate e só passam quando todas as linhas atômicas referenciadas passam. Nenhuma linha pode ficar sem oráculo, ADR/rastreabilidade aplicável e estado de revisão.
