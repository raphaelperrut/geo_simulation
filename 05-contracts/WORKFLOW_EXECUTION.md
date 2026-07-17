# Workflow Execution Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0` (correção pré-implementação da Fase B)
- **JSON Schema:** [`schemas/workflow-execution.schema.json`](schemas/workflow-execution.schema.json)
- **ADRs:** ADR-017, ADR-018 e ADR-019

O contrato materializa `WorkflowRun → Operation → Job → TaskAttempt`, com ids, tenancy, idempotência, fingerprints, attempts, lineage e promoção oficial de outputs.

## Cancelamento e progresso

Estados de Job/TaskAttempt são `PENDING`, `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCEL_REQUESTED`, `CANCELLED`, `TIMED_OUT` e `BLOCKED`. `CANCELLING` e as etapas `PREPARING`, `EXECUTING`, `COMPOSITING` e `PUBLISHING` são fases de progresso. `COMPLETED_AFTER_CANCEL_REQUEST` é disposição registrada quando a execução física termina após a solicitação, sem criar estado terminal concorrente.

O worker verifica o cancel token antes de download, carga do modelo, inferência, entre tiles, antes da composição e antes da publicação. Inferência GPU monolítica não promete interrupção imediata.
