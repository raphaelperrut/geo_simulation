# ADR-047 — Edit Revision, histórico, undo/redo e concorrência

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Editing
- **Classe:** Domain lifecycle
- **Issues:** GEO-1604, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2404
- **Depende de:** ADR-020, ADR-044, ADR-046, ADR-057
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A reversibilidade era princípio, mas faltava decidir como revisões, variações, aceite e concorrência seriam representados sem sobrescrever resultados anteriores.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Revisões imutáveis com ponteiro de sessão e optimistic concurrency
- Sobrescrita do último resultado
- Command stack apenas no browser
- Snapshots mutáveis no mesmo objeto raster

## Decisão

- `EditSession` mantém lifecycle e ponteiros; cada resultado ou alteração material gera `EditRevision` imutável com parent revision opcional e referências de lineage.
- Undo/redo move o ponteiro ativo ou cria ação explícita; não apaga revisão. Variações são revisões irmãs derivadas da mesma base.
- Comandos mutáveis exigem `expected_version`/ETag; conflito retorna estado atual e não faz last-write-wins silencioso.
- Aceite registra decisão humana, actor, timestamp e quality gates; publicação é workflow separado.

## Consequências

- Histórico completo e colaboração segura.
- Crescimento de metadados e artefatos controlado por retenção.
- UI precisa tratar conflitos e branches de variação.
- Rejeições permanecem auditáveis sem serem publicadas.

## Invariantes e restrições

- Artefato-fonte e revisão anterior nunca são sobrescritos.
- Undo não remove evidência.
- Aceite não altera bytes do resultado.
- Concorrência exige versão esperada.

## Migração e rollback

Uma UI pode reduzir funcionalidades, mas deve continuar lendo a cadeia de revisões. Migração nunca colapsa revisões aceitas/publicadas.

## Evidências e validação

- testes de state machine
- testes concorrentes
- replay de histórico
- E2E undo/redo/variações/aceite

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
