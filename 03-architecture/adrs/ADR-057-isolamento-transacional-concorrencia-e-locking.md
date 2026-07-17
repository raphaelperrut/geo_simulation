# ADR-057 — Isolamento transacional, concorrência e locking

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Consistency
- **Issues:** FOUND-0017, FOUND-0018, FOUND-0027, GEO-0203, GEO-1701
- **Depende de:** ADR-016, ADR-038, ADR-043, ADR-044
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

UoW e Postgres estavam definidos, mas faltava escolher isolamento, locks e limites de transação para evitar lost update, deadlocks e transações longas envolvendo storage/IA.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- READ COMMITTED + optimistic concurrency por padrão
- SERIALIZABLE em todas as transações
- Pessimistic locking global
- Last-write-wins sem versionamento

## Decisão

- Usar `READ COMMITTED` como padrão. Aggregates mutáveis usam coluna `version` e update condicional para optimistic concurrency.
- Locks de linha/advisory ou `SERIALIZABLE` são exceções locais para invariantes demonstradas, documentadas e cobertas por teste de contenção.
- Uma UoW altera um bounded context. Chamadas de rede, object storage, GPU ou processamento longo ocorrem fora da transação.
- Outbox é gravado no mesmo commit. Deadlocks/serialization failures usam retry limitado e idempotente.

## Consequências

- Boa concorrência sem locks longos.
- Aplicação precisa tratar conflito 409/versão.
- Casos excepcionais exigem análise.
- Evita segurar conexão durante job pesado.

## Invariantes e restrições

- Nenhuma transação aguarda inferência ou upload.
- Update de aggregate verifica versão.
- Retry transacional não duplica efeito externo.
- Lock não atravessa contexts.

## Migração e rollback

Mudança de isolamento é por use case e ADR sucessor se transversal. Colunas de versão não são removidas enquanto houver clients concorrentes.

## Evidências e validação

- testes concorrentes
- deadlock/serialization injection
- architecture test para UoW boundary
- pool/transaction duration metrics

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
