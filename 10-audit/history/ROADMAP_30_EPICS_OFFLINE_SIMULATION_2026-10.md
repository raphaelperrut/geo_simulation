# Functional epics v2 and offline migration contract — 2026-10-10

> PROPOSAL ONLY. Project #2 is unchanged. The source 35 legacy sprints and their closure authorities remain normative until formally superseded.

## Decomposition and functional acceptance

The previous 26 candidate epics become **30** (five functional outcomes in SPRINT-001 instead of one); all 230 canonical IDs have one primary candidate epic and one proposed consolidated sprint. Candidate acceptance statements are in the locally delivered `epic_acceptance_contracts_30.csv`, reviewed alongside `issue_to_epic_230.csv`.

- 001-01: modular foundation, repo boundaries, ownership, lint, architecture tests; conformance evidence.
- 001-02: tenant boundary, transactions, jobs/outbox and lineage, tests for isolation and idempotence.
- 001-03: geospatial/AI contract schemas, source policy, planner/router and manifests; schema and contract checks.
- 001-04: quality, security, observability and A0_EXIT decision, retaining independent gates.
- 001-05: reproducible development environment, CI, bootstrap, smoke and architecture readiness.

SPRINT-008 is split by behavior: GEO-1801..1803 -> classification and raster correction (008-01); GEO-1901..1904 -> vector extraction (008-02). All remaining outcomes retain their provisional original assignments for review. There is **no assertion of complete semantic acceptance of all 230 individual ACs**: the audit checked dossier structure; evidence-bearing AC checks remain a gate.

## Offline simulation

The delivered `build_and_simulate.py` and `test_simulator.py` use *no network, GitHub API, authentication or write credentials*. Snapshot of Project #2: 253 items; 230 canonical records, 23 non-canonical, 12 proposed macro-sprints, 30 epic candidates, status preserved (219 Backlog/10 Done/1 Blocked). Positive: complete mapping and reverse replay restores exact in-memory state. Negative: reject stale Closure Sprint, stale Status, existing proposed field, bad item reference. Unit and optional snapshot integration tests passed locally.

**Not a deployable migrator**: missing newly approved GitHub field/option IDs, a protected snapshot and durable remote journal, authorization, and real compare-and-swap handling. Never send proposed mutations to GitHub as-is.

## Contract and rollback preconditions

1. Closure Sprint remains read-only historical closure authority. Separate new Delivery Sprint and Functional Epic options are proposed; no deletion/renaming of historical 35.
2. Pre-apply: approved per-issue semantic review, 245 occurrence dependencies, 23 extra item reconciliation, current-state re-export and SHA-256 comparison, expected old values per item.
3. Remote migration implementation must use minimal credential scopes, allowlisted new field IDs/option IDs, validation-only dry-run as default, manual approval for apply, per-item journal and resumability.
4. Rollback must be conditional on unchanged written field values, not a blind overwrite, and must stop on concurrent edits.
5. Do not mutate Status, Milestone, issue states, historical epic tracking issues, `99-source/`, or `Closure Sprint`.
6. QA sentinel relevant to touched validators; repository-governance and architecture-boundaries green at final HEAD.
7. Owner approval gate separate for documentation merge and Project cutover.

## Acceptance of this PR

This PR may be reviewed as a **draft proposal**, not as authorization to merge a new normative baseline or execute cutover. Implement real transactional Project writes only in a separately approved stage.
