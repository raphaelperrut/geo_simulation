# ADR-044 — Modelo de objetos, identificadores e value objects canônicos

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Domain modeling
- **Issues:** GEO-0101, GEO-0102, GEO-0104, FOUND-0005, FOUND-0006
- **Depende de:** ADR-041
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Os aggregates estavam catalogados, mas faltava uma decisão única sobre identidade, versões, timestamps, value objects, referências entre contextos e a proibição de um modelo de objetos global.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Modelo context-first com IDs opacos e value objects locais
- Modelo ORM global compartilhado por todos os contextos
- DTOs públicos usados diretamente como entities
- Microserviços com duplicação integral do modelo desde o início

## Decisão

- Cada bounded context define entities, aggregates e value objects próprios; não existe entidade universal `Asset`, `Run` ou `Operation` compartilhada.
- Novos aggregates persistentes usam identificador UUIDv7 gerado pela aplicação, exposto como string opaca. IDs externos de provedores permanecem separados e tipados.
- Timestamps são UTC, RFC 3339 nas bordas e timezone-aware internamente. Aggregates mutáveis possuem `version` monotônica para concorrência otimista.
- Referências cross-context usam IDs opacos, snapshots versionados ou contratos publicados; nunca objetos ORM nem foreign keys com cascata de escrita entre owners.
- Value objects validam invariantes no domínio consumidor; primitives realmente estáveis ficam no Shared Kernel mínimo aprovado.

## Consequências

- Reduz acoplamento semântico e colisões de nomes.
- Mappers/ACLs são necessários nas integrações.
- UUIDv7 melhora ordenação sem depender de sequência global.
- O modelo persistente deixa de ser sinônimo do modelo de domínio.

## Invariantes e restrições

- Um aggregate possui um único write owner.
- DTO público não é automaticamente entity interna.
- `created_at`, `updated_at` e `version` não podem ser manipulados pelo cliente.
- IDs não codificam nomes, caminhos ou dados pessoais.

## Migração e rollback

Mudança de estratégia de ID exige camada de tradução e migração sem reutilização de identificadores. Value objects antigos permanecem legíveis enquanto contratos publicados estiverem suportados.

## Evidências e validação

- testes unitários de invariantes
- architecture tests de imports
- schema lint para IDs/timestamps/version
- testes de serialização e compatibilidade

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
