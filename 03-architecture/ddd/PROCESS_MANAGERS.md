# Process managers and sagas

## Ownership

Processing owns coordination state only. A process manager may remember correlation IDs, participant IDs, deadlines, compensation status and result references. It must not copy or enforce invariants belonging to Editing, Raster, AI, Storage, Segmentation or Analysis.

| Process manager | Trigger | Participants | Completion signal | Compensation |
|---|---|---|---|---|
| EditExecutionSaga | EditRequested | Catalog, Raster, AI, Storage, Editing | EditRevisionCreated | cancel job; expire unreferenced artifacts; leave edit session retryable |
| SegmentationExecutionSaga | SegmentationRequested | Raster, AI, Storage, Segmentation | SegmentationCompleted | cancel invocation; expire temporary artifacts |
| AnalysisExecutionSaga | AnalysisRequested | Raster, Storage, Analysis | AnalysisCompleted | cancel work; preserve diagnostic artifact |
| ExportPublicationSaga | ExportRequested | Catalog, Raster, Storage, Projects | ExportCompleted | revoke publication pointer; retain immutable audit evidence |

No saga uses distributed ACID transactions. Each step is idempotent, events use outbox/inbox deduplication, and compensations are explicit business/operational actions rather than database rollback across schemas.
