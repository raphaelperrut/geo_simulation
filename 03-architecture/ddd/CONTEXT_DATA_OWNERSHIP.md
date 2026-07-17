# Data ownership and persistence boundaries

- one schema per Bounded Context;
- no cross-context foreign keys, triggers or cascade deletes;
- external IDs are opaque strings with no ORM navigation;
- read models may join events/snapshots but are disposable and read-only;
- migrations are produced and executed by the owning context;
- cross-context consistency is eventual unless a published synchronous decision is explicitly required;
- object bytes do not imply domain ownership: Storage owns object references/hash/retention, while Raster/Editing/Analysis own the meaning of their outputs.

The authoritative schema names are `identity`, `projects`, `catalog`, `raster`, `editing`, `segmentation`, `ai`, `storage`, `processing` and `analysis`.
