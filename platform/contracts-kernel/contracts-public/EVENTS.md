# Event Taxonomy and Envelope Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/event-envelope.schema.json`](schemas/event-envelope.schema.json)
- **ADRs:** ADR-016 e ADR-034

Categorias distintas e não intercambiáveis:

- `DomainEvent`: fato durável dentro do bounded context;
- `IntegrationEvent`: fato publicado via Transactional Outbox;
- `TaskMessage`: comando técnico de fila, com retry e leasing;
- `ProgressEvent`: atualização efêmera, descartável e não autoritativa;
- `AuditEvent`: evidência imutável, redigida e com retenção própria.

Cada categoria tem schema, transporte, retenção e consumers próprios. ProgressEvent não reconstrói estado de negócio; TaskMessage não substitui DomainEvent; AuditEvent nunca contém secrets ou headers não permitidos.
