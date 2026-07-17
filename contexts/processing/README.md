# Processing Bounded Context

**Type:** `supporting`  
**Schema owner:** `processing`

## Mission

Workflows, planos, jobs, tentativas, quotas e process managers cross-context.

## Aggregate roots

`WorkflowRun`, `ExecutionPlan`, `Operation`, `Job`, `ComputeBudget`.

## Boundary

This context may change only its own aggregates and schema. References to other contexts are opaque IDs or immutable snapshots. Synchronous integration uses a local port and a published contract; asynchronous integration uses versioned events and transactional outbox.

## Internal layout

- `domain/`: aggregates, value objects, domain policies and domain events;
- `application/`: commands, queries, use cases, local ports and transaction boundaries;
- `adapters/`: persistence, HTTP, queue, geospatial/runtime/provider adapters;
- `contracts-public/`: producer-owned published language;
- `tests/`: unit, contract and architecture tests.
