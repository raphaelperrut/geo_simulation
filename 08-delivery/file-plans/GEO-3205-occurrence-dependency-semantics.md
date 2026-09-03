# Supplemental file plan — GEO-3205 occurrence dependency semantics

## Identity and authorization boundary

- Canonical owner Issue: `GEO-3205`.
- Related canonical Issues: `GEO-1003`, `GEO-0801`.
- Purpose: `Occurrence-aware dependency semantics and temporal dependency correction`.
- Change type: `DOCUMENTATION / ROADMAP / GOVERNANCE`.
- Runtime/backend/frontend impact: `NONE`. A contrary discovery requires `FAIL_CLOSED`.
- Date: `2026-09-03`.
- Baseline: `68b9521066f63c748b400236b8c3f5912987d9f0`.
- Discovery status: `INCOMPLETE / FAIL_CLOSED`; this is not an executable implementation authorization.
- Canonical technical owner of GEO-3205: `Analysis`, per its original file plan and Phase C issue-context matrix.
- Repository routing owner: `@raphaelperrut`, per root `CODEOWNERS`.
- Session mode: `PLANNING` with the explicit Owner exception permitting only this supplemental document and its documentary versioning. No normative implementation is authorized.

The Owner's restricted exception authorizes CREATE of this file and, only if
required by an existing convention, a minimal reference in the original
[GEO-3205 file plan](GEO-3205.md). No mandatory reciprocal-reference convention
was found in the applicable branch/worktree policy, Sprint Review Standard or
the existing file-plan validation code. The original file plan is unchanged.
The supplement is linked to one existing canonical Issue; it is neither a new
Issue nor a new product occurrence.

This exception expires on delivery of this documentary plan and report. It
does not grant permission to implement any table row below, execute product
work, change remote state, or bypass ownership. Owner review and Codex review
do not create independent human review.

## Root problems

### DP-01 — GEO-3205

`AC-GEO-3205-FR-01` requires “segmenta, vetoriza, calcula índice quando bandas
existem e gera relatório”. The consumer is `GEO-3205@2.11` (visual Sprint 30).
The appropriate calculation producer and required occurrence must be resolved
without creating a temporal cycle.

Evidence inspected:

- `08-delivery/issues/GEO-3205.md` and its file/test plans preserve the same
  complete E2E requirement; no particular index is selected there.
- `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`, row
  `AC-GEO-3205-FR-01`, requires numeric geospatial fixtures and resulting artifacts.
- `10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` identifies
  `GEO-2002@3.2` as calculation of NDVI, NDWI, NDMI, NDBI, SAVI, EVI and BSI
  when bands exist; `GEO-2003@3.2` provides approximate RGB indices with a
  limitation warning. These are candidate producers, not interchangeable capabilities.
- Both candidates have the derived prerequisite `GEO-2001@3.2` (band mapping).
  `GEO-2704@2.10`, the current derived prerequisite of GEO-3205, is a release
  gate, not an index-calculation producer.
- `10-audit/PHASE_B_SPRINT_MATRIX.csv` and
  `03-architecture/REQUIREMENT_DEPENDENCY_DAG.md` specify `3.2 <- 2.11;1.5`.
  Adding a consumer prerequisite from `2.11` to the closure in `3.2` would
  therefore contradict the Sprint gate order.
- `02-product/SPRINT_OUTCOMES_CATALOG.md` places spectral/zonal analysis in
  `3.2` (visual Sprint 32). It is not evidence that a particular earlier
  primitive already satisfies the E2E requirement.

### DP-02 — GEO-1003 / GEO-0801

`GEO-1003@1.9` needs `GEO-0801@1.9 ENABLING_SLICE` (visual Sprint 16), not the
later closure of GEO-0801 in `2.3` (visual Sprint 22).

- Capability: approved segmentation materializes a validated MaskPlan as a
  Mask Artifact; the two types remain distinct.
- Planned satisfaction artifacts already named by the producer file plan:
  `/10-audit/evidence/GEO-0801/1.9/mask-plan-conformance.json` and
  `/10-audit/evidence/GEO-0801/1.9/review.json`.
- Producer test plan defines the slice oracle and `closure_authority=NO`.
- Producer closure remains `GEO-0801@2.3`, `IMPLEMENTATION_OWNER`,
  `closure_authority=YES`; the earlier evidence is not Issue closure.
- ADR-081, Decision/Invariants/Traceability, identifies `mask.segment.v1`,
  the MaskPlan/materialization boundary and the three relevant occurrences.
- Existing evidence is planned, not executed. No satisfaction or closure is
  asserted by this document.

## Candidate solution space — no A/B/C selected

| Candidate | Evidence needed before choosing | Current discovery |
|---|---|---|
| A — producer already exists earlier | An existing earlier capability/contract/primitive demonstrably satisfies the actual index criterion | Not established by the focused sources; not assumed and not conclusively excluded |
| B — existing producer requires enabling slice | Exact minimal index capability, band-mapping prerequisite, slice artifacts/evidence, and an admissible Sprint no later than 2.11 | Candidate producers GEO-2002/GEO-2003 and prerequisite GEO-2001 identified; minimal scope and placement unresolved |
| C — GEO-3205 occurrence is scheduled too early | Evidence that full calculation is needed and the first Sprint satisfying every E2E component, including report, is identified | 3.2 supplies candidate calculations; complete consumer placement is not established |

The instruction to prefer A, then B, then C is preserved. No issue is moved,
no slice is created, and no producer is declared sufficient. A future plan must
select the applicable paths after this evidence is resolved, not authorize the
union of every hypothetical solution.

## Candidate dependency model and existing mechanisms

Names `ISSUE_CLOSURE` and `OCCURRENCE_EVIDENCE` are candidate minimum modes,
subject to reuse of equivalent existing terminology. No equivalent satisfaction
scope was found in the inspected schemas:

- Phase B has one row per Issue with `explicit_issue_dependencies`, count and
  Sprint gates; the fields are enforced by `PHASE_B_DEPENDENCY_FIELDS` in
  `10-audit/validate_phase_f.py`.
- Phase F edge fields are `issue_id`, `depends_on`, `dependency_type`, `basis`,
  `blocking`, enforced by `DEPENDENCY_FIELDS` in that same validator.
- `PHASE_B_NORMATIVE` and `PHASE_F_DERIVED_EXECUTION` describe provenance,
  not satisfaction scope; preserve that separate dimension.
- The occurrence matrix already owns occurrence ID, role, scope and closure
  authority. Reuse those IDs; visual Sprint labels must not replace legacy IDs.
- No standalone JSON Schema for roadmap dependencies/occurrences was located
  in the inspected validator paths. Do not create a parallel public runtime
  contract to model documentary prerequisites.

Future model requirements, not active normative changes:

1. Bind blocked ID, blocker ID, scope, consumer occurrence, required producer
   occurrence, required capability/artifact and satisfaction evidence.
2. Keep the producer's single closure authority separate. Satisfied
   occurrence evidence does not mean the producer Issue is CLOSED.
3. Reject unknown occurrences, missing capability/evidence definitions,
   producer-after-consumer order, invalid/multiple closure authority, and
   temporal cycles including inherited Sprint gates. Same-Sprint edges still
   require acyclic execution ordering.
4. Project only Issue-closure relations as native GitHub blockers. A partial
   occurrence prerequisite must not keep the consumer blocked until later
   Issue closure. Repository evidence remains normative; no remote mutation
   belongs to this correction stage.
5. Count normative direct relations once per canonical relation, separately
   from scopes/bindings, native-projectable relations and Phase F-derived
   sequencing. Do not count the same relation twice because its mode changes.
6. Dependency satisfaction is not Ready: require an OPEN Issue, authorized
   current Sprint/occurrence, satisfied gates, no explicit Blocked/In Review
   condition and execution authorization. An unblocked future Issue remains
   Backlog; do not manufacture dependencies to enforce Sprint scheduling.

The source hierarchy must remain field-specific: the Phase B dependency matrix
is the normative relation source checked against Issue dependency sections;
the occurrence matrix is authority for roles/closure but projects Phase B
dependency lists. The Phase F Issue matrix supplies derived sequencing and
projects Phase B relations. The Phase F edge matrix must not silently promote
derived sequencing into a new Phase B requirement.

## Read-only multi-occurrence sentinel

Method: inspect only the 13 named producers' scope/occurrence rows and incoming
direct relations in the Phase B/F matrices, plus the associated consumer
occurrence rows. No audit of all Issue specifications was performed. Incoming
means a consumer requires the listed producer. `NO_DEPENDENCY` means no such
explicit incoming edge in these matrices; it does not mean absence of Sprint
gates or of the producer's own prerequisites. Classification covers provenance
layers separately; the derived cases below are not extra entries in the 79
Phase B relations.

| Producer | Classification | Evidence / limit |
|---|---|---|
| GEO-0004 | NO_DEPENDENCY | No incoming direct B/F edge |
| GEO-0005 | OCCURRENCE_EVIDENCE_REQUIRED | Derived GEO-0201@0.1 and @0.2 need the API-first decision in @0.1, before @0.3 conformance closure; @1.2 may use closure |
| GEO-0201 | ISSUE_CLOSURE_CORRECT | Incoming API consumers occur at 1.2 or later and require persistent/versioned API capability, delivered by closure @1.2; no early consumer edge found |
| GEO-0202 | ISSUE_CLOSURE_CORRECT | Repository/business-schema consumers occur at 1.2 or later; closure @1.2 delivers that capability |
| GEO-0801 | OCCURRENCE_EVIDENCE_REQUIRED | Normative GEO-1003@1.9 needs enabling @1.9; consumers at 2.3 or later are not thereby reclassified |
| GEO-2304 | AMBIGUOUS | Derived GEO-2803@1.4 precedes even producer baseline @1.11; GEO-2305@2.8 can require closure @2.8. See HIGH S-01 |
| GEO-2406 | AMBIGUOUS | Derived GEO-2403@2.9 may need only backend @2.2, but the inspected consumer row does not establish whether @2.9 frontend/history closure is also required |
| GEO-2705 | NO_DEPENDENCY | No incoming direct B/F edge; outgoing prerequisites were not audited |
| GEO-2902 | OCCURRENCE_EVIDENCE_REQUIRED | Derived GEO-2907@2.11 needs RC_BASELINE @2.11, not SCALE_EXTENSION closure @3.4; consumer @3.4 remains separately scoped |
| GEO-2903 | NO_DEPENDENCY | No incoming direct B/F edge |
| GEO-2905 | NO_DEPENDENCY | No incoming direct B/F edge |
| GEO-2906 | NO_DEPENDENCY | No incoming direct B/F edge |
| GEO-2907 | NO_DEPENDENCY | No incoming direct B/F edge; its use of GEO-2902 is recorded under that producer |

Counts: `ISSUE_CLOSURE_CORRECT=2`, `OCCURRENCE_EVIDENCE_REQUIRED=3`,
`NO_DEPENDENCY=6`, `AMBIGUOUS=2`; total `13`.

### S-01 — HIGH structural temporal inconsistency; unresolved

The Phase F-derived edge `GEO-2803 -> GEO-2304` applies to consumer
`GEO-2803@1.4`, while the earliest producer occurrence is
`GEO-2304@1.11 MVP_BASELINE`, followed by closure `@2.8`.
The Phase B Sprint matrix also makes `1.11` depend on `1.4`. Treating the
current edge as blocking that consumer therefore produces an impossible
temporal prerequisite. Selecting the existing intermediate occurrence alone
does not resolve it. Whether the edge is wrong, needs a different producer,
or needs a scheduling/slice correction is unresolved within this sentinel.
This is not proof of a cycle in the 79-edge Phase B Issue-only graph.

Register only: do not add remediation writes for GEO-2803/GEO-2304 or alter
their requirements/ADR under this exception. Owner-directed focused resolution
is required before claiming the future graph is ready. The two unequivocal
derived-scope cases must also be covered by shared model regression tests;
their complete documentary remediation inventory is not auto-authorized here.

## Validator, projection and minimization findings

- `validate_phase_b.py` extracts Issue dependency sections, compares the
  Phase B dependency matrix, detects Issue/Sprint cycles and hardcodes 79
  edges. Its CLI writes `phase-b-validation.json`; it was not executed.
- `validate_phase_f.py` provides `validate_phase_b_dependency_source`,
  `validate_phase_f_dependency_projections`, `validate_dependencies`,
  `validate_sprint_dag`, `sprint_precedes`, path/owner validation and the
  exactly-one-closure check inside `validate_repository`. Its CLI writes
  `phase-f-validation.json`; neither the aggregate nor CLI was executed.
- Phase F currently uses `file-plans/*.md` and requires 230 files. This
  authorized supplement produces 231 matching documents. A future minimal
  fix must distinguish canonical Issue plans from registered supplements,
  without creating a 231st Issue or suppressing validation of canonical plans.
  This incompatibility is discovered by code inspection, not a claimed test run.
- No separate supplemental Markdown file-plan schema/CLI or ownership
  authorization checker was found. Reuse pure path/owner functions for a
  bounded structural check and inspect actual ownership sources; do not call
  `validate_repository` as a substitute in this stage.
- `PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` pins both Phase B script and
  result hashes; its B entry must be reconciled only after factual validation.
  Preserve unrelated A/C/D/E entries and do not fabricate aggregate PASS from
  focused results.
- New regression cases can use in-memory fixtures in one new test module;
  no separate fixture files or runtime tests are needed for the model itself.
- `validate_final_readiness.py --check` is read-only and validates attested
  hashes; observational file counts alone do not require an attestation update.
  No change to that validator is established as necessary. If B/C changes
  planned-file-row counts, `final-readiness-validation.json` becomes a
  conditional projection requiring explicit approval, not an automatic write.
- `manifest.json` contains 79-edge and occurrence totals, but the inspected
  Final Readiness manifest checks do not require new dependency-mode counts.
  Keep it out of the confirmed inventory until an actual affected invariant
  establishes necessity. Existing file-count metadata is not blanket authority
  to refresh manifests/status.
- Existing GEO-0801 spec, file plan and test plan already define both
  occurrences, capability, evidence paths and closure. They are read-only
  inputs to DP-02; no further producer edit is established as necessary.
- Do not create the producer evidence files now: future runtime execution,
  rather than documentary planning, must produce factual evidence.

## Inventory completeness and stop condition

The confirmed inventory below is a bounded proposal, NOT the full write set
for an implementation. Its model/source/projection needs are established;
solution-dependent DP-01 writes remain indeterminate:

- A: exact earlier producer/capability and any incorrect producer reference
  are not established.
- B: choose the actual producer, band-mapping scope, required occurrence and
  exact slice artifacts before proposing producer spec/file/test-plan changes.
- C: determine the destination Sprint from all E2E requirements before
  proposing origin/destination Sprint documents, catalog, occurrence/file-plan,
  criteria and aggregate projection changes.
- Existing candidate source locations include
  `08-delivery/issues/GEO-2001.md`, `08-delivery/issues/GEO-2002.md`,
  `08-delivery/issues/GEO-2003.md`,
  `08-delivery/sprints/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md`
  and `08-delivery/sprints/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md`.
  These are discovery leads, not proposed write operations or proof that
  either destination is correct.
- S-01 prevents approval of a claim that the shared temporal model has no
  additional structural HIGH. Do not expand the inventory to repair it by guess.

Verdict: `OCCURRENCE_DEPENDENCY_FILE_PLAN_FAIL_CLOSED`. Resolve the missing
producer/placement and the sentinel HIGH before issuing a complete minimal
file plan for Owner authorization. No A/B/C choice is implied by the inventory.

## Ownership, preflight, evidence and rollback

Role owners `Analysis`, `AI` and `QA` below come from the original Issue file
plans / `PHASE_F_FILE_PLAN_MATRIX.csv`. Central documentary files have no
more-specific technical owner established by those plans; use their actual
`CODEOWNERS` owner `@raphaelperrut`, not an invented discipline. A CODEOWNERS
handle is routing/ownership evidence, not an independent approval or writer
grant. Root fallback covers noncentral paths; `/10-audit/` has explicit coverage.

Every future row requires explicit Owner approval of this supplemental scope,
even when the original product file plan lists that path: those occurrences
are not being executed now. Central sequencing also requires the policy's
collision preflight. Current documentary writer: the single Codex session
preparing this file. No subagents or concurrent writers were started.

Preflight: clean main at the supplied SHA; remote heads inspection returned
only main at that SHA; open PR list empty; one initial local worktree; local
historical branches inspected. The collision register has no entry overlapping
this supplemental path. Existing product collisions are preserved.

Documentary branch: `fix/GEO-3205-occurrence-dependency-file-plan`, following
the mandatory work-ID grammar instead of the nonbinding suggested name.
Sibling worktree: `geo_simulation-dependency-occurrence-plan`. This is not an
implementation branch. No PR, push, remote change or new canonical Issue.

Validation for this stage is restricted to this file's structure, exact
CREATE/MODIFY inventory, path and owner-source checks, local diff allowlist and
`git diff --check`. At `2026-09-03T18:51:39-03:00`, Windows / Python 3.12,
an inline read-only `python -B -c` check returned exit 0: 19 unique proposed
paths, operation/class counts, MODIFY existence / CREATE absence, required
identity/status fields, 13 sentinel classifications and source references
passed. It reused only `canonical_path_key` and, for role owners,
`validate_owner` from Phase F; roles were matched against the file-plan matrix
and the handle against CODEOWNERS. It did not invoke the aggregate validator.
The worktree allowlist contained only this supplemental file. This is a bounded
structural/source check, not an existing standalone supplemental-schema checker
or proof of complete implementation scope. Staged diff checking and final
commit verification are reported in the delivery response. Phase B/F aggregates,
Final Readiness and runtime/backend/frontend checks remain `NOT_EXECUTED`.

Risk: the authorized supplement is not yet compatible with the aggregate
Phase F file-count assumption. Preserve this observation; do not modify that
validator now or represent this branch as merge-ready. No normative evidence
is overwritten. Before integration, rollback is limited to the documentary
commit/branch; no main history rewrite or evidence deletion. After integration,
use a dedicated reviewed revert. Next responsible party: Owner for the
unresolved scope/producer/placement and subsequent exact-path approval.

## AUTHORIZED IMPLEMENTATION OPERATIONS — PENDING OWNER APPROVAL

`STATUS: DISCOVERED, NOT YET AUTHORIZED FOR WRITE`

Despite the required heading, NONE of these future writes is currently
authorized. This is the confirmed partial inventory only; approve no execution
while the completeness stop condition above remains. All rows require Owner
exception/approval = `YES`. No DELETE is proposed.

Inventory classes: `S` = normative source / plan (including the source fields
of a mixed matrix); `V` = validator/test; `P` = affected projection/attestation.
Projection rows authorize neither new requirements nor stale PASS attestations.

| Path | Operation | Owner | Reason | Required by | Class |
| ---- | --------- | ----- | ------ | ----------- | ----- |
| /03-architecture/REQUIREMENT_DEPENDENCY_DAG.md | MODIFY | @raphaelperrut | Define scope/satisfaction and separate normative counts from native projection; preserve Sprint DAG unless a later selected solution requires amendment | MODEL | S |
| /04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md | MODIFY | @raphaelperrut | Document native-projectability and dependency-satisfied versus Ready using existing Sprint/Gate/Evidence fields; no remote operations | MODEL | S |
| /08-delivery/issues/GEO-3205.md | MODIFY | Analysis | Bind the E2E index criterion to the evidence-selected producer and prerequisite; no choice or scheduling change authorized yet | DP-01 | S |
| /08-delivery/issues/GEO-1003.md | MODIFY | AI | Bind the current prerequisite to GEO-0801@1.9 evidence rather than @2.3 closure, including its Phase F block | DP-02 | S |
| /08-delivery/test-plans/GEO-3205.md | MODIFY | QA | Specify selected producer/occurrence evidence and temporal regression oracle without weakening AC-GEO-3205-FR-01 | DP-01 | S |
| /08-delivery/test-plans/GEO-1003.md | MODIFY | QA | Require slice satisfaction with GEO-0801 still OPEN and reject missing/incorrect slice evidence | DP-02 | S |
| /10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Represent normative satisfaction scopes/bindings in the existing source and reflect the selected DP-01 relation without duplicate counting | MODEL | S |
| /10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Bind consumer/producer occurrences while preserving role and closure authority; reconcile dependency projection fields | MODEL | S |
| /10-audit/validate_phase_b.py | MODIFY | @raphaelperrut | Check scopes, temporal order/cycles and source symmetry; replace unconditional 79-edge assumption with validated relation counts | VALIDATION | V |
| /10-audit/validate_phase_f.py | MODIFY | @raphaelperrut | Validate occurrence-aware B/F projections, one closure, evidence bindings and temporal cycles; distinguish supplemental from canonical plans | VALIDATION | V |
| /10-audit/tests/test_occurrence_dependencies.py | CREATE | @raphaelperrut | Positive/negative in-memory fixtures for both modes, missing occurrence/artifact/evidence, future producer, same-Sprint/Sprint cycles, unique closure, native-projectability, Ready and the unequivocal sentinel cases | VALIDATION | V |
| /10-audit/tests/test_phase_f_shared_path_validation.py | MODIFY | @raphaelperrut | Adapt existing exact-header/dependency projection tests and cover canonical-plan counting with the supplemental document without weakening collision checks | VALIDATION | V |
| /10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Reconcile affected Phase B dependency projections and keep aggregate dependencies distinct from occurrence bindings | PROJECTION | P |
| /10-audit/PHASE_F_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Project mode/bindings without confusing normative/derived provenance or native issue-closure blocking | PROJECTION | P |
| /10-audit/phase-b-validation.json | MODIFY | @raphaelperrut | Factual affected-validator result with separate relation/scope/native/cycle counts; no invented PASS | PROJECTION | P |
| /10-audit/phase-f-validation.json | MODIFY | @raphaelperrut | Factual affected occurrence/projection/file-plan validation result | PROJECTION | P |
| /10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json | MODIFY | @raphaelperrut | Reconcile only the changed Phase B script/result entry after factual validation; preserve other phase evidence | PROJECTION | P |
| /10-audit/phase-f-reviews/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md | MODIFY | @raphaelperrut | Reconcile GEO-1003 prerequisite display with the required GEO-0801 enabling slice | PROJECTION | P |
| /10-audit/phase-f-reviews/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md | MODIFY | @raphaelperrut | Reconcile GEO-3205 prerequisite or removal only after the evidence-selected solution | PROJECTION | P |

Confirmed partial inventory: `paths=19`, `CREATE=1`, `MODIFY=18`, `DELETE=0`;
`source/plan=8`, `validators/tests=4`, `projections/attestations=7`.
These are not final implementation counts. Solution-dependent additions and
sentinel remediation remain unapproved and must be resolved before completeness.
