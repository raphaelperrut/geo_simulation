# Job Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0` (correção pré-implementação da Fase B)
- **Schema normativo:** [`schemas/workflow-execution.schema.json`](schemas/workflow-execution.schema.json)
- **ADRs:** ADR-017 a ADR-019

Job pertence a uma Operation, contém fila, prioridade, resource envelope, `idempotency_key`, `operation_fingerprint`, `input_hash`, retry, timeout, leasing e attempts. Retry cria `TaskAttempt` com `attempt_number` próprio. Apenas um output é promovido oficialmente por compare-and-set dentro do UnitOfWork.

## Estados canônicos

`PENDING`, `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCEL_REQUESTED`, `CANCELLED`, `TIMED_OUT` e `BLOCKED`.

- `CANCELLING` é `progress_phase`, não estado persistido;
- `LEASED` é condição derivada de `worker_id`/`lease_expires_at`, não estado;
- `COMPLETED_AFTER_CANCEL_REQUEST` é `completion_disposition`, não estado;
- `PREPARING`, `EXECUTING`, `COMPOSITING` e `PUBLISHING` são fases de progresso.

Transições inválidas são rejeitadas e auditadas. Cancelamento é cooperativo e não promete interrupção instantânea de kernel GPU monolítico.
