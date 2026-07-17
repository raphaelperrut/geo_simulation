# ADR-055 — Envelope de eventos e semântica de entrega

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Messaging contract
- **Issues:** FOUND-0018, FOUND-0026, FOUND-0046, GEO-2601
- **Depende de:** ADR-016, ADR-018, ADR-034, ADR-048
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

O contrato EVENTS diferenciava categorias, mas faltava ADR que fixasse entrega, ordenação, idempotência e relação entre eventos de domínio, integração, task, progresso e auditoria.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Envelope normativo + at-least-once + consumers idempotentes
- Exactly-once distribuído como premissa
- Mensagens sem schema compartilhando uma fila
- Usar ProgressEvent para reconstruir estado

## Decisão

- Ratificar o Event Envelope v1 com categorias não intercambiáveis: DomainEvent, IntegrationEvent, TaskMessage, ProgressEvent e AuditEvent.
- IntegrationEvents e TaskMessages têm entrega at-least-once. Consumers deduplicam por event/message ID e chave semântica; exactly-once end-to-end não é prometido.
- Ordem é garantida somente quando exigida por aggregate, usando `aggregate_version`; não existe ordenação global. Lacunas/duplicatas acionam retry/reconciliation.
- DomainEvent é gravado no UoW; IntegrationEvent sai pelo outbox. ProgressEvent é efêmero e não autoritativo. AuditEvent segue ADR-049.

## Consequências

- Semântica realista de mensageria.
- Consumers precisam de inbox/deduplicação quando produzem efeitos.
- Reconciliation torna-se parte operacional.
- Categorias evitam uso indevido de filas/logs.

## Invariantes e restrições

- Evento contém tenant, correlation e causation aplicáveis.
- TaskMessage não substitui fato de domínio.
- ProgressEvent perdido não corrompe estado.
- Consumer não aplica aggregate_version regressiva.

## Migração e rollback

Transporte pode mudar sem alterar o envelope/semântica. Eventos já publicados mantêm consumers/adapters durante a janela de compatibilidade.

## Evidências e validação

- contract tests do envelope
- teste duplicate/out-of-order
- outbox dispatcher test
- reconciliation test
- schema compatibility

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
