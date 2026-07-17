# Boundary conformance checklist

A change passes only when all applicable answers are **yes**:

- Is the write owner one of the ten canonical contexts?
- Is PLATFORM used only for adapters/governance and never as aggregate/schema owner?
- Does each aggregate have exactly one repository and schema owner?
- Are cross-context references opaque IDs or immutable snapshots?
- Is every integration represented by a local port plus a producer-owned public contract/event?
- Are commands distinct from facts/events?
- Does Processing coordinate without reimplementing participant invariants?
- Are UI/API/workers free of binding domain rules?
- Are external SDK/runtime types translated by an ACL?
- Are contract compatibility, import, schema ownership and migration tests present?
