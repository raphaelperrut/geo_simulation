---
plan_kind: SUPPLEMENTAL
canonical_owner_issue: GEO-3205
---

# Supplemental file plan — GEO-3205 occurrence dependency semantics

## Identity, version and authorization boundary

- Canonical owner Issue: GEO-3205.
- Related canonical Issues: GEO-1003, GEO-0801.
- Purpose: Occurrence-aware dependency semantics and temporal dependency correction.
- Change type: DOCUMENTATION / ROADMAP / GOVERNANCE.
- Runtime/backend/frontend impact: NONE. Contrary discovery requires FAIL_CLOSED.
- Date: 2026-09-03.
- Main baseline: 68b9521066f63c748b400236b8c3f5912987d9f0.
- Previous documentary commit: c559b91abb276bc3e2f2809b3912988ea758c421.
- Documentary branch: fix/GEO-3205-occurrence-dependency-file-plan.
- Technical/documentary owner of GEO-3205: Analysis, from its canonical file plan.
- Repository CODEOWNERS routing: @raphaelperrut.
- Session: PLANNING with the explicit restricted Owner exception.
- Current authorized write: MODIFY this supplemental file ONLY, followed by one
  documentary commit. No implementation, push, PR or remote mutation is authorized.
- Status: named decisions resolved; complete temporal implementation inventory
  NOT CLOSED because of additional findings T-01/T-02/T-03 below.
- Verdict: OCCURRENCE_DEPENDENCY_FILE_PLAN_FAIL_CLOSED.

This revision supersedes the previous unresolved A/B/C discussion and the
19-path partial inventory. It does not supersede the canonical Issue, criteria,
ADRs or matrices. This is one supplementary governance document owned by an
existing Issue, not a new Issue, Story, occurrence or canonical file plan.
The original GEO-3205 file plan remains unmodified in this documentary step.
No mandatory bidirectional-reference convention was found; the identity above
is explicit. Its later modification in the inventory is for the selected
occurrence move, not for adding a reciprocal link.

The scoped decisions below are implementation proposals pending Owner approval,
not completed normative changes. Planned evidence references are not evidence
of execution. All product implementation remains NOT_STARTED / NOT_EXECUTED.

## DP-01 — GEO-3205: decision C

### Required capability and producer

AC-GEO-3205-FR-01 requires: segment, vectorize, calculate an index when bands
exist, and generate a report. This is a real analytical E2E, not a release
checklist, a mock calculation or statistics merely resembling an index.

Selected producer: GEO-2002@3.2, IMPLEMENTATION_OWNER / closure_authority=YES.
Capability: calculate NDVI, NDWI, NDMI, NDBI, SAVI, EVI and BSI when their
required real bands exist, using band mapping from GEO-2001@3.2.
Artifact: numeric georeferenced index output with bands, CRS/grid/nodata,
hash and lineage, evidenced by GEO-2002's existing geospatial test plan and
/10-audit/evidence/GEO-2002/3.2/review.json. The latter is a planned execution
destination, not an existing PASS. Consumer evidence must demonstrate the
calculation inside the full E2E and reference the producer's accepted evidence.

Evidence, not name matching:

- 08-delivery/issues/GEO-3205.md, objective, occurrence and Phase F sections;
  08-delivery/test-plans/GEO-3205.md; and the canonical FR row in
  10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv preserve the same complete
  behavior and numerical geospatial oracle.
- 08-delivery/issues/GEO-2002.md states the actual formulas and real-band
  condition. Its sole occurrence is 3.2. Its test plan owns the calculation
  oracle, rather than an E2E consumer owning production implementation.
- 08-delivery/issues/GEO-2001.md owns band mapping in 3.2, already required
  by GEO-2002 through Phase F. Retain that existing execution prerequisite.
- 08-delivery/issues/GEO-2003.md supplies approximate RGB indices with warnings;
  it is not a replacement for real spectral calculation. It is not added as
  another mandatory dependency of GEO-3205.
- The focused index/statistics/derived-calculation search in the occurrence
  matrix and traced sources found earlier GEO-1802@2.7 area statistics and
  GEO-1903/GEO-1904 geometric measurements, not an earlier spectral calculator.
  Scientific-raster constraints in 05-contracts/ARTIFACTS.md preserve data;
  they do not implement calculation. GEO-3205 cites no other sufficient
  earlier calculation primitive.
- Segmentation is available through GEO-0801@2.3, classified/vector outputs
  through the 2.7 scope, and scenario reporting through GEO-2203@2.8. The
  latter already documents real-versus-simulated results, prompts/models and
  metrics. AC-GEO-3205-FR-01 does not demand the advanced analytical report
  engine of 3.3. Do not expand its requirement to justify delaying to 3.3.
- Sprint 3.2 outcomes deliver band mapping and indices. Sprint 3.2 currently
  depends on 2.11 and 1.5; an edge from the 2.11 consumer to this calculation
  would therefore be temporally impossible.

### A/B/C disposition

| Option | Decision | Reason |
|---|---|---|
| A — PRODUCER_ALREADY_EXISTS_EARLIER | Rejected on the inspected evidence | No sufficient earlier spectral capability was identified; area statistics and contracts are not calculation implementation |
| B — EXISTING_PRODUCER_NEEDS_ENABLING_SLICE | Not selected | No accepted scope separates an earlier minimal formula/band-mapping slice. Selecting an arbitrary formula and advancing its producer would invent a delivery boundary merely to retain the old date |
| C — GEO_3205_IS_SCHEDULED_TOO_EARLY | SELECTED | Use the existing complete calculation delivery unit and schedule its E2E after it, in the first sufficient Sprint, 3.2 |

This decision preserves the preference for an evidenced earlier producer or
existing well-defined slice. It does not claim that a new slice is technically
impossible; it declines to invent one without an existing acceptance boundary.

### Planned delta

- Current: GEO-3205@2.11, visual Sprint 30, VALIDATION_OWNER, closure YES.
- Planned: GEO-3205@3.2, visual Sprint 32, same role and closure authority.
- New normative pair: GEO-3205 requires GEO-2002, mode ISSUE_CLOSURE,
  required producer occurrence GEO-2002@3.2.
- Keep existing derived GEO-3205 -> GEO-2704@2.10.
- Keep GEO-3301@3.5 -> GEO-3205, now resolving to closure @3.2.
- No new producer occurrence and no new Issue. Replace one occurrence ID;
  occurrences remain 245. Preserve internal legacy Sprint IDs.
- 2.11 membership: 11 -> 10. 3.2 membership: 4 -> 5.
- Move all six GEO-3205 criterion Sprint assignments, without adding,
  deleting or weakening a criterion. Preserve historical literal-source
  sections with an explicit current-allocation amendment.
- Explicitly qualify the 2.11 RC outcome: it no longer claims this postponed
  spectral E2E as completed. The 3.2 gate requires it after calculation.
  Keep the Sprint DAG edges unchanged; do not make 2.11 wait for 3.2.
- Reconcile occurrence/Issue/Sprint, file/test-plan and review projections.
  The existing canonical GitHub Issue would later retain identity/Epic and
  change Sprint 30 -> Sprint 32 in Project projection, under separate remote
  authorization; no Epic ID, Project field or remote mutation is invented here.
- DP-01 temporal inversion: RESOLVED IN PLAN, not implemented.

Exact future paths: inventory rows 1, 3, 4, 11, 13–19, 20–40, 41, 47, 48
as applicable to model/validation/projection; rows 21–26 are shared.
Producer specs/file plans/test plans for GEO-2001/2002/2003 need no write.

## DP-02 — GEO-1003 requires the enabling occurrence of GEO-0801

Before: the normative pair GEO-1003 -> GEO-0801 is flat at Issue level and
cannot distinguish the enabling delivery from closure in 2.3.

After: GEO-1003@1.9 requires GEO-0801@1.9 ENABLING_SLICE using
OCCURRENCE_EVIDENCE. Its required capability is approved MaskPlan
materialization through mask.segment.v1 / SAM-SAMGeo to a Mask Artifact.
A plan is not a materialized mask.

Satisfaction requires the already-planned producer artifacts:

- /10-audit/evidence/GEO-0801/1.9/mask-plan-conformance.json;
- /10-audit/evidence/GEO-0801/1.9/review.json;
- matching occurrence, approved scope, criterion results and artifact
  hash/lineage; no NOT_EXECUTED or documentary PASS accepted as execution.

The producer Issue may remain OPEN. Its closure authority remains
GEO-0801@2.3 IMPLEMENTATION_OWNER, visual Sprint 22. The enabling slice
remains visual Sprint 16, closure_authority=NO.
ADR-081's MaskPlan/materialization decision and the existing GEO-0801
spec/file/test plans already establish this separation. They require no edit.

This is a mode change of one of the existing 79 normative pairs, not a new
pair. Native GitHub blocked-by is inappropriate for this relation because it
would wait for the producer's later Issue closure. Remove that native
projection only in a separately authorized future remote step; retain the
normative repository/evidence relation.

Exact future paths: rows 1, 2, 5, 12, 16, 20–27, 33, 35–37, 41, 45.
The shared manifest/result rows report separated counts, not fake satisfaction.

## DP-03 — GEO-2803 / GEO-2304: decision A

Selected: A — NO_REAL_DEPENDENCY on GEO-2304.

Root cause: the Phase F-derived prerequisite confused internal synthetic
metadata/hash/lineage with the later publication/export provenance package.
GEO-2803@1.4 is POLICY_OWNER in Catalog, establishing synthetic identification,
prompt/engine/seed/parameters and hashes. Its criterion does not require
packaging an exported image, C2PA profile, watermark or export verifier.
GEO-2304@1.11 is the MVP publication gate; @2.8 is its compatible
extension/hardening and sole closure authority.

Evidence: GEO-2803 spec, canonical criterion and file/test plans;
GEO-2304 spec and file/test plans; Sprint 1.4, 1.11 and 2.8 outcome context;
ADR-082 distinguishes internal classification/hash/lineage from interoperable
export provenance and says the former alone is insufficient for the latter.
That does not make the earlier internal metadata producer depend on the
later exported package.

Remove only the derived GEO-2803 -> GEO-2304 pair and its displays.
Do not add an inverse pair or new normative requirement, move either Issue,
create an enabling occurrence, weaken export policy or change ADR-082.
The pair is NOT among the 79 Phase B normative relations.
GEO-2305@2.8 -> GEO-2304@2.8 remains, as explained below.

B (earlier producer slice) and C (move consumer) are rejected because they
solve a prerequisite that the consumer's criterion does not require.
DP-03 temporal inversion: RESOLVED IN PLAN, not implemented.

Exact future paths: rows 6, 20–27, 33, 36, 41, 44.
Normative delta 0; derived pair delta -1 (307 -> 306 for the resolved scope).

## Final decisions for the named occurrence-aware relations

The table describes bindings. Canonical pair counts are separate. All evidence
paths below are planned execution outputs already named in the respective
producer file/test plans, not files being created by this documentary change.
A review must bind its reported artifact/test results to the exact required
scope and occurrence.

| Consumer | Producer | Consumer occurrence | Producer occurrence | Mode | Evidence / required capability | Native-projectable |
|---|---|---|---|---|---|---|
| GEO-0201 | GEO-0005 | @0.1 | @0.1 DECISION_OWNER | OCCURRENCE_EVIDENCE | /10-audit/evidence/GEO-0005/0.1/review.json; API-first YAML and frontend consumption decision | NO |
| GEO-0201 | GEO-0005 | @0.2 | @0.1 DECISION_OWNER | OCCURRENCE_EVIDENCE | Same decision evidence, usable by the early API validation occurrence | NO |
| GEO-0201 | GEO-0005 | @1.2 | @0.3 CONFORMANCE_REVIEW | ISSUE_CLOSURE | /10-audit/evidence/GEO-0005/0.3/review.json; final API-contract conformance including earlier decision | NO at canonical-pair level: the same pair also has early evidence bindings |
| GEO-1003 | GEO-0801 | @1.9 | @1.9 ENABLING_SLICE | OCCURRENCE_EVIDENCE | mask-plan-conformance.json and review.json at /10-audit/evidence/GEO-0801/1.9; MaskPlan -> Mask Artifact | NO |
| GEO-2907 | GEO-2902 | @2.11 RC_BASELINE | @2.11 RC_BASELINE | OCCURRENCE_EVIDENCE | /10-audit/evidence/GEO-2902/2.11/review.json; tiling without empty tiles, compression/invalidation, numerical/geospatial fixture and hashes | NO |
| GEO-2907 | GEO-2902 | @3.4 SCALE_EXTENSION | @3.4 SCALE_EXTENSION | ISSUE_CLOSURE | /10-audit/evidence/GEO-2902/3.4/review.json; scale benchmarks and earlier RC evidence | NO at canonical-pair level: the RC binding must not wait for this closure |
| GEO-2403 | GEO-2406 | @2.9 | @2.2 BACKEND_OWNER | OCCURRENCE_EVIDENCE | /10-audit/evidence/GEO-2406/2.2/review.json; registry, persistence, search and versioning through the AI public contract | NO |
| GEO-2305 | GEO-2304 | @2.8 | @2.8 COMPATIBLE_EXTENSION | ISSUE_CLOSURE | /10-audit/evidence/GEO-2304/2.8/review.json; complete export package and per-format provenance conformance, redaction and hashes | YES, eligible; derived provenance does not itself mandate remote projection |
| GEO-3205 | GEO-2002 | @3.2 | @3.2 IMPLEMENTATION_OWNER | ISSUE_CLOSURE | /10-audit/evidence/GEO-2002/3.2/review.json; real-band index outputs and numeric oracle | YES |

Only GEO-1003 -> GEO-0801 is a mode change inside the current 79.
GEO-3205 -> GEO-2002 is the single proposed addition to that normative set.
The pairs involving GEO-0005, GEO-2902, GEO-2406 and GEO-2304 are currently
Phase F-derived execution relations and remain in that provenance layer.

Closure authorities preserved: GEO-0005@0.3, GEO-0801@2.3,
GEO-2902@3.4, GEO-2406@2.9, GEO-2304@2.8.
Do not conflate the scope of the consumer's current occurrence with all
capabilities that its producer will eventually deliver.

### Resolving GEO-2304 and GEO-2406

GEO-2304: ISSUE_CLOSURE_CORRECT for the remaining consumer GEO-2305@2.8.
GEO-2305 requires provenance in exported GeoTIFF/COG in the complete-package
outcome of 2.8. GEO-2304@2.8 owns per-format profiles and hardening; its
1.11 minimum safe export baseline is not asserted sufficient for that complete
delivery. Keep closure @2.8. Remove the unrelated GEO-2803 edge under DP-03.

GEO-2406: OCCURRENCE_EVIDENCE_REQUIRED for GEO-2403@2.9.
GEO-2403's literal criterion is suggesting a prompt, converting intent into a
technical prompt and recording the final prompt. GEO-2406's existing Phase B
resolution and occurrence scopes put registry/persistence/search/versioning
in 2.2, and favorites/recents/history UX over the same API in 2.9.
Recording a final prompt is not the entire library-history UI. The required
backend is sufficient without declaring the later frontend extension closed.

Neither decision remains AMBIGUOUS for the named DAG relation. No producer
spec edit is needed: their existing scope boundaries are reused, not rewritten.

### Two applicability corrections directly adjacent to the named cases

- GEO-0005 -> GEO-0003: retain the derived ISSUE_CLOSURE pair but apply it only
  to GEO-0005@0.3 CONFORMANCE_REVIEW, requiring GEO-0003@0.3. Its @0.1
  DECISION_OWNER consumes the already accepted API ADRs, not future ADR
  ratification. GEO-0003's scope registers/ratifies decisions without competing
  decisions. Do not apply the later conformance prerequisite to the earlier
  decision occurrence.
- GEO-2907 -> GEO-2901: retain the derived ISSUE_CLOSURE pair for
  GEO-2907@3.4 SCALE_EXTENSION only, requiring GEO-2901@3.4 optimization.
  Do not apply future window/cache/large-workload benchmarks to RC_BASELINE
  @2.11. The existing GEO-2907 occurrence split and GEO-2901 scope support
  this restriction. It neither creates a slice nor removes the scale gate.

These are applicability changes, not extra normative pairs or new mode names.
Their exact consumer specs are rows 8 and 9; shared matrices, checker/tests
and the 0.1 / 2.11 review projections are already inventoried.

## Completed incoming-edge sentinel: 13 multi-occurrence Issues

Method: the named producer's occurrence scopes and incoming B/F relations.
NO_DEPENDENCY means no incoming direct consumer edge in these matrices, not
absence of its own prerequisites or Sprint gates. Outgoing findings are
reported separately; this prevents a misleading all-clear for GEO-2705.

| Producer | Final classification | Related consumer / reason |
|---|---|---|
| GEO-0004 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-0005 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-0201@0.1 and @0.2; later @1.2 closure binding remains separate |
| GEO-0201 | ISSUE_CLOSURE_CORRECT | API consumers in 1.2 or later need the persistent/versioned API at closure @1.2 |
| GEO-0202 | ISSUE_CLOSURE_CORRECT | Repository/business-schema consumers in 1.2 or later need closure @1.2 |
| GEO-0801 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-1003@1.9; later GEO-0802/0803/0804/0805 and GEO-1801 retain closure semantics |
| GEO-2304 | ISSUE_CLOSURE_CORRECT | GEO-2305@2.8 after removing the false GEO-2803 prerequisite |
| GEO-2406 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-2403@2.9 consumes backend @2.2 |
| GEO-2705 | NO_DEPENDENCY | No incoming B/F edge; its outgoing temporal defect T-02 remains a blocker |
| GEO-2902 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-2907@2.11; scale @3.4 separately scoped |
| GEO-2903 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2905 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2906 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2907 | NO_DEPENDENCY | No incoming B/F edge; its outgoing bindings are recorded above |

Totals: ISSUE_CLOSURE_CORRECT=3; OCCURRENCE_EVIDENCE_REQUIRED=4;
NO_DEPENDENCY=6; AMBIGUOUS=0. Total=13.

## Planned model: minimal extension of existing sources

No equivalent satisfaction-mode field exists in the inspected schemas.
Use ISSUE_CLOSURE and OCCURRENCE_EVIDENCE, retaining existing provenance
names PHASE_B_NORMATIVE and PHASE_F_DERIVED_EXECUTION. Provenance and
satisfaction mode are different dimensions. Do not promote execution
sequencing into a normative requirement merely by adding metadata.

Sources by field:

- PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv: authoritative normative pairs,
  checked against canonical Issue prerequisite sections.
- PHASE_F_ISSUE_REVIEW_MATRIX.csv: authoritative derived execution pairs and
  their occurrence applicability; Phase B fields remain projections.
- PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv: authority for occurrence identity,
  role, exclusive scope and closure; dependency fields project source bindings.
- PHASE_F_DEPENDENCY_MATRIX.csv: one derived row per canonical pair/provenance,
  not the authority for new requirements.

Extend existing CSV contracts in code; no new public runtime schema:

| Location | Minimal planned field extension |
|---|---|
| Phase B dependency source | Append dependency_requirements, a JSON array of occurrence bindings for the row's explicit dependencies |
| Phase F Issue source | Append derived_dependency_requirements for derived bindings; project Phase B requirements separately as dependency_requirements |
| Phase F occurrence projection | Append dependency_requirements containing only bindings applicable to that row |
| Phase F dependency projection | Preserve issue_id, depends_on, dependency_type, basis, blocking; append requirements (binding array) and native_projectable (canonical-pair eligibility) |

Each binding has these deterministic fields:

    depends_on
    blocked_occurrence
    required_blocker_occurrence
    dependency_mode
    required_capability
    required_artifact
    satisfaction_evidence
    native_projectable

The row supplies blocked Canonical ID; depends_on supplies blocker Canonical
ID. Occurrence IDs must resolve to those IDs. Even ISSUE_CLOSURE explicitly
resolves to the producer's unique closure occurrence; do not leave an ambiguous
later/earlier choice to the projector. Capability, artifact and evidence use
traceable producer criterion/test-plan references and planned evidence
destinations, not fabricated achieved state. Canonical-pair uniqueness is
checked independently of the number of applicable occurrence bindings.

ISSUE_CLOSURE: satisfied only by the producer's closure-authority evidence,
including required earlier occurrences and gates. It is eligible for native
projection if no other binding of that same pair contradicts closure semantics.

OCCURRENCE_EVIDENCE: satisfied by the required occurrence's scoped evidence;
producer Issue CLOSED is neither necessary nor a substitute for missing
artifact evidence. All occurrence-evidence pairs in this plan are
native_projectable=NO. Mixed applicability across occurrences is represented
by multiple bindings using the same two modes, not a third MIXED mode.
A later closure binding cannot justify a native blocker that prolongs an
earlier consumer's prerequisite.

Existing flat derived bindings must not be blindly copied onto every consumer
occurrence. Explicit applicability is required and missing scope fails closed.
The remaining temporal findings below must be settled before migration can
pass. Do not exempt derived edges from temporal checking to obtain zero cycles.

### Dependency satisfied versus Ready

Dependency satisfied means all normative prerequisites applicable to the
current occurrence have valid satisfaction evidence under their own mode.
Keep explicit derived execution prerequisites and Sprint gates independently
enforced as applicable; dropping native projection does not drop them.

Ready additionally requires: canonical Issue OPEN, current authorized
Sprint/occurrence, mandatory gates satisfied, no explicit Blocked or In Review
condition, and execution authorization. An unblocked future Issue remains
Backlog. No artificial issue blocker may be created merely to hold a future
Sprint out of Ready. Do not change remote Project status in this correction.

## Planned validators and fixtures

Use one new pure documentary helper, 10-audit/occurrence_dependencies.py,
reused by validate_phase_b.py and validate_phase_f.py. The helper must not
write files or import/execute either aggregate as a side effect.

New tests use in-memory fixtures in
10-audit/tests/test_occurrence_dependencies.py; no separate fixture paths.
Adapt exact-header/complete-fixture coverage in the existing
10-audit/tests/test_phase_f_shared_path_validation.py without weakening
collision or ownership checks.

Required tests/checks:

1. Valid closure and valid occurrence-evidence with producer still OPEN.
2. Unknown/mismatched occurrence IDs or missing capability/artifact/evidence
   definition fail; NOT_EXECUTED evidence cannot satisfy a dependency.
3. Producer occurrence later than consumer fails. Same-Sprint dependencies
   require acyclic execution order. Check inherited Sprint gates as well as
   direct occurrence edges and closure-to-earlier-occurrence obligations.
4. Exactly one closure authority for every canonical Issue; no enabling
   occurrence silently promoted to closure. Zero/multiple closure fails.
5. Whole-Issue native projection that extends a slice blocker fails; a mixed
   canonical pair cannot be split into duplicate native edges.
6. Regression fixtures for all decided relations and the rejected
   GEO-2803 -> GEO-2304 edge; applicability of GEO-0005/GEO-2907.
7. Negative fixtures preserve detection of T-01/T-02/T-03 below rather than
   blessing them through a default closure mapping.
8. Ready/Backlog truth table including OPEN/CLOSED, Sprint authorization,
   gates, Blocked/In Review, execution permission and both evidence modes.
9. Source/projection symmetry for affected B/F columns, GEO-3205 assignment
   in Issue/criterion/file-plan/surface/review projections and Phase C Sprint
   membership. No broad DDD reclassification.
10. Canonical/supplement identity tests described next, including malformed
    supplements, unknown owner Issue, missing/duplicated canonical plan,
    mismatched canonical H1 and duplicate/misclassified supplemental identity.

Future affected B/F executions must yield factual results before updating
their JSON results and the Phase B hash entry in the legacy attestation.
Preserve unrelated A/C/D/E attestation entries. A Final Readiness --check may
then verify consistency; no runtime/backend/frontend suite or whole A–G rerun
is required solely by this documentary change.

## Physical plans versus canonical plan identity

Current physical glob count: 231 Markdown files. Canonical plans: 230.
Supplemental plans: 1, this file. Canonical Issue count remains 230.

Deterministic planned strategy:

- Canonical filename must exactly match (FOUND|GEO)-[0-9]{4}.md and belong
  to the canonical Issue-ID set. Validate its existing canonical H1 against
  that ID. Require exact set equality, not just a numerical count.
- Supplemental filename must match an existing canonical ID plus a nonempty
  descriptive suffix; metadata must contain plan_kind: SUPPLEMENTAL and
  canonical_owner_issue matching that ID. This file carries that metadata.
- A supplement may not supply a missing canonical plan or create another
  canonical identity. Unknown/malformed extra Markdown files fail closed,
  rather than disappearing through a permissive glob filter.
- Report canonical_file_plans, supplemental_file_plans and
  physical_file_plan_files separately. Keep manifest phase_f_file_plans=230
  explicitly canonical, not physical.
- The supplement is governance for an existing Issue; do not add a new row
  representing a 231st Issue to the canonical file-plan matrix.
- No registry, relocation, deletion, original-plan reciprocal link or new
  canonical Issue is needed for this distinction.

Affected checker/test paths are rows 23–26. Current aggregate Phase F still
has the incompatible physical-count assumption. This document does not repair
it, and no aggregate PASS or merge-readiness is claimed.

## Planned counts for the resolved scope

These figures apply the explicit decisions above in memory. They are NOT a
claim that the complete temporal correction has passed.

| Metric | Current | Proposed resolved-scope delta/result |
|---|---:|---:|
| Normative direct canonical pairs | 79 | 80 |
| Kept normative pairs | — | 79: 78 unchanged modes + 1 mode change |
| ADD normative | — | 1: GEO-3205 -> GEO-2002 |
| REMOVE normative | — | 0 |
| MODE_CHANGE normative | — | 1: GEO-1003 -> GEO-0801 |
| ISSUE_CLOSURE normative | Implicit flat schema | 79 |
| OCCURRENCE_EVIDENCE normative | Not represented | 1 |
| CURRENT_NATIVE_PROJECTABLE, semantically correct | 78 | Planned 79 |
| Flat/native whole-Issue projection assumption | 79 | Not an invariant; no remote change made |
| Derived execution canonical pairs | 307 | 306: remove GEO-2803 -> GEO-2304 |
| Derived pairs receiving early evidence bindings | Not represented | 3: GEO-0201/0005, GEO-2907/2902, GEO-2403/2406 |
| Derived pairs with applicability restriction only | Not represented | 2: GEO-0005/0003, GEO-2907/2901 |
| Total B/F canonical pairs | 386 | 386: +1 normative, -1 derived |
| New producer occurrences | 0 | 0 |
| Sprint occurrence moves | — | 1: GEO-3205 2.11 -> 3.2 |
| Occurrence IDs replaced | — | 1 old ID removed, 1 new ID replacing it; no net addition |

CURRENT_NATIVE_PROJECTABLE=78 is a semantic planning calculation over the
79 normative pairs, excluding the known early GEO-1003 prerequisite. The
stored schema cannot currently express that distinction. The reported remote
79 native edges are user-supplied baseline context, not a fresh remote audit.
No native-projectability total is claimed for all 306 derived relations:
derived sequencing is not automatically projected remotely.

Structural counts preserved: FOUND=56; GEO=174; canonical=230;
occurrences=245; criteria=1611; Sprints=35; duplicate canonical IDs=0;
canonical file plans=230; physical plans=231. File-plan matrix rows stay 2007:
move GEO-3205 rows/evidence destination, do not add runtime paths.

### In-memory graph results and scope of proof

At 2026-09-03, Windows / Python 3.12, inline read-only python -B -c
calculations consumed the B/F relation, occurrence and Sprint matrices without
executing their validators or editing sources.

- Proposed normative Issue graph: 0 cycle components.
- Proposed complete B/F canonical-pair Issue graph: 0 cycle components.
- Sprint-only DAG: 0 cycle components.
- Named corrections and their scoped prerequisites can be ordered acyclically.
- Full B/F occurrence-plus-Sprint-gate projection after those changes:
  8 remaining producer-after-consumer bindings, forming 2 cyclic strongly
  connected components. This is NOT zero temporal cycles.
- A component count is not a count of every possible cycle path. Do not
  report the Issue-only zero as if it proved temporal acyclicity.

The complete mechanical check was a dependency/occurrence consistency check,
not an audit of 230 Issue specifications. Only the additional implicated
consumer specs and producer scope excerpts were inspected after it flagged
them. No product tests or Phase B/F aggregate was run.

## Additional temporal blockers — stop, do not expand writes automatically

The following unchanged Phase F-derived relations remain blocking in source.
They cannot be hidden by a native-projection decision or by counting only
Phase B edges. This discovery prevents the requested READY verdict.

| Finding | Current impossible binding(s) | Evidence and unresolved decision |
|---|---|---|
| T-01 HIGH | GEO-1007@0.2 -> GEO-0105@1.1 | Model Manager diagnostic/lazy-loading scope is earlier than the backend-port contract Issue. The relation is explicitly derived and blocking. Decide whether the contracts are really prerequisites or whether the scope must change; do not remove the edge solely because it is inconvenient |
| T-02 HIGH | GEO-2705@0.2 -> GEO-0501@1.5, GEO-0503@1.5, GEO-0505@1.5, GEO-2302@1.11, GEO-2303@2.8; and GEO-2705@1.11 -> GEO-2303@2.8 | The existing Phase B resolution makes @0.2 a smoke harness and @1.11 the complete matrix/release gate. Scope restriction may fix the first four prerequisites, but Export COG @2.8 is later than both occurrences. Determine whether that edge is spurious or needs a real delivery correction |
| T-03 HIGH | GEO-2805@2.2 -> GEO-2802@2.10 | Sensitive-template governance explicitly includes blocking export without metadata/approval; later export-block policy may be a real enabling dependency. Removal without tracing the actual policy/contract producer could weaken a required protection |

Two cycle witnesses, with arrows meaning requires:

    GEO-2705@1.11 -> GEO-2303@2.8 -> start(2.8)
      -> done(1.11) -> GEO-2705@1.11

    GEO-2805@2.2 -> GEO-2802@2.10 -> start(2.10)
      -> done(2.9) -> start(2.9) -> done(2.2) -> GEO-2805@2.2

T-01 and the early harness bindings join the first cyclic component through
the inherited 0.3/1.x gates. The two witnesses suffice to refute a temporal
zero claim; the mechanical result above contains all eight late bindings.

No A/B/C guess is recorded for these newly identified findings. No extra
remediation write is added to the inventory for them. In particular, no
GEO-1007/GEO-2705/GEO-2805 spec, producer spec or extra Sprint dossier is
silently authorized. A complete future inventory depends on those decisions;
the 48 exact rows below cover the resolved named scope, not all required
remediation of the remaining graph. Next step requires Owner direction for
this focused additional planning, not implementation of a knowingly failing
temporal model.

## Ownership, minimization and validation of this documentary revision

All inventory handles are explicit; no ambiguous R abbreviation.
Analysis, AI, Catalog, PLATFORM, Raster and QA come from the canonical file
plans / PHASE_F_FILE_PLAN_MATRIX ownership rows. Every path is also routed
by root CODEOWNERS to @raphaelperrut (explicit /10-audit/ coverage or fallback).
Technical/documentary owner and GitHub handle are not interchangeable.
No CODEOWNERS, human role or independent-review claim is changed.

All future rows require Owner exception/approval=YES. Even an existing
product file-plan entry does not authorize execution of that future occurrence
now. A future implementation also needs clean baseline, single writer,
collision preflight, its own authorized branch/worktree and review.

The 19 prior rows were revalidated, not copied as a closed plan. The F Issue
matrix is classified by its derived-source fields, not wholly as a projection.
Additional rows follow from the selected Sprint move, decided multi-occurrence
bindings and deterministic supplemental identity. No conditional A/B/C union
remains for the named scope.

Excluded writes: no producer spec changes for GEO-0801, GEO-2304, GEO-2406,
GEO-2902 or GEO-2001/2002/2003; no ADR/contract migration; no runtime fixture
files; no new status file; no collision-register change absent new runtime
paths; no historical evidence/SHA256SUMS rewrite; no final-readiness result
refresh merely for observational physical file count; no new Epic/Project
document invented. Current reports with copied allocation/counts are included;
historical reports retain their cutoff.

Planning validation:

- Exact inventory path existence and CREATE absence checked read-only.
- Owners compared with CODEOWNERS and canonical file-plan matrix roles.
- Inventory operations: only MODIFY/CREATE; DELETE=0.
- Supplemental metadata and exactly 13 sentinel classifications checked.
- Only this supplemental file may appear in the step diff.
- git diff --check required before documentary commit.
- No standalone supplemental-schema/authorization CLI exists in the inspected
  tooling; the bounded structural/source checks must not be reported as an
  aggregate Phase F PASS.
- Phase B/F, Final Readiness, runtime/backend/frontend: NOT_EXECUTED in this
  planning step. No source/projection consistency PASS is claimed before
  implementation.
- The identity strategy preserves 230 canonical plans, but its checker
  implementation remains pending.

Executed bounded check on 2026-09-03 (Windows, Python 3.12, inline
python -B -c): exit 0, 48 unique rendered inventory rows matching the
discovered inventory, 46 existing MODIFY targets, two absent CREATE targets,
all listed role owners matching the canonical file-plan matrix, handle routing
matching CODEOWNERS, 13 unique sentinel entries, exact 230 canonical-plan/Issue
set equality, 231 physical plans, zero untracked files and supplement-only diff
against c559b91abb276bc3e2f2809b3912988ea758c421. git diff --check returned
exit 0. These structural checks passed; the temporal graph check separately
reported the two cyclic components above and is not an implementation PASS.

Rollback before integration: revert only this documentary commit in a dedicated
reviewed change or discard the isolated documentary branch without touching main.
Never rewrite main or delete evidence. After integration, use a reviewed revert.
This planning exception expires at delivery of the document and report.

## AUTHORIZED IMPLEMENTATION OPERATIONS — PENDING OWNER APPROVAL

STATUS: DISCOVERED, NOT YET AUTHORIZED FOR WRITE

NONE of these proposed operations is currently authorized. All rows require
explicit Owner approval. Conditional=NO means required by the selected named
solutions, NOT that the complete graph is ready or execution approved.
The inventory is exact for the resolved scope, but cannot be called FINAL
while T-01/T-02/T-03 lack selected remedies. Do not approve execution from this
table alone.

S = source/spec/plan, including authoritative fields of mixed matrices.
V = validators/tests. P = affected projections/results/attestations.
Every path has CODEOWNERS routing @raphaelperrut in addition to its listed owner.

| # | Path | Operation | Owner | Reason | Required by | Conditional? | Class |
|---|---|---|---|---|---|---|---|
| 1 | /03-architecture/REQUIREMENT_DEPENDENCY_DAG.md | MODIFY | @raphaelperrut | Definir escopos, satisfação, contagens e a emenda de alocação sem inverter gates de Sprint | MODEL | NO | S |
| 2 | /04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md | MODIFY | @raphaelperrut | Definir native-projectability e Ready; projeção futura de Sprint 32 sem operação remota | MODEL | NO | S |
| 3 | /02-product/SPRINT_OUTCOMES_CATALOG.md | MODIFY | @raphaelperrut | Transferir GEO-3205 de 2.11 para 3.2 e explicitar limite do RC | DP-01 GEO-3205 | NO | S |
| 4 | /08-delivery/issues/GEO-3205.md | MODIFY | Analysis | Emendar occurrence para 3.2 e registrar GEO-2002 como prerequisite de closure | DP-01 GEO-3205 | NO | S |
| 5 | /08-delivery/issues/GEO-1003.md | MODIFY | AI | Exigir GEO-0801@1.9 por evidence sem closure @2.3 | DP-02 GEO-1003/GEO-0801 | NO | S |
| 6 | /08-delivery/issues/GEO-2803.md | MODIFY | Catalog | Remover prerequisite derivada de export/audit package; preservar AC de metadados | DP-03 GEO-2803/GEO-2304 | NO | S |
| 7 | /08-delivery/issues/GEO-0201.md | MODIFY | PLATFORM | Vincular a decisão @0.1 nas occurrences iniciais e conformance @0.3 na entrega @1.2 | MULTI | NO | S |
| 8 | /08-delivery/issues/GEO-0005.md | MODIFY | PLATFORM | Restringir ratificação GEO-0003 à CONFORMANCE_REVIEW @0.3; não bloquear DECISION_OWNER @0.1 | MULTI | NO | S |
| 9 | /08-delivery/issues/GEO-2907.md | MODIFY | Raster | RC consome GEO-2902@2.11; closure/otimização GEO-2901 só se aplicam à extensão @3.4 | MULTI | NO | S |
| 10 | /08-delivery/issues/GEO-2403.md | MODIFY | AI | Vincular biblioteca backend GEO-2406@2.2 sem exigir a extensão de UI @2.9 | MULTI | NO | S |
| 11 | /08-delivery/test-plans/GEO-3205.md | MODIFY | QA | Transferir gate de occurrence e rastrear evidência numérica do produtor selecionado | DP-01 GEO-3205 | NO | S |
| 12 | /08-delivery/test-plans/GEO-1003.md | MODIFY | QA | Formalizar o oráculo de satisfação com GEO-0801 OPEN e slice concluída | DP-02 GEO-1003/GEO-0801 | NO | S |
| 13 | /08-delivery/file-plans/GEO-3205.md | MODIFY | Analysis | Transferir occurrence e path de review planejado para 3.2, preservando paths de testes runtime | DP-01 GEO-3205 | NO | S |
| 14 | /08-delivery/sprints/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md | MODIFY | @raphaelperrut | Remover alocação corrente de GEO-3205, ajustar contagens/DDD e delimitar RC; preservar trecho histórico | DP-01 GEO-3205 | NO | S |
| 15 | /08-delivery/sprints/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md | MODIFY | @raphaelperrut | Adicionar GEO-3205 após cálculo, ajustar contagens/DDD e demonstração E2E | DP-01 GEO-3205 | NO | S |
| 16 | /10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Adicionar metadados de satisfação; converter DP-02 e adicionar somente GEO-3205 → GEO-2002 | MODEL | NO | S |
| 17 | /10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv | MODIFY | @raphaelperrut | Transferir somente os seis sprint_ids de GEO-3205, sem criar/remover/redefinir critérios | DP-01 GEO-3205 | NO | S |
| 18 | /10-audit/PHASE_B_ISSUE_MATRIX.csv | MODIFY | @raphaelperrut | Transferir sprints de GEO-3205, mantendo identidade, requisitos e prioridade | DP-01 GEO-3205 | NO | S |
| 19 | /10-audit/PHASE_B_SPRINT_MATRIX.csv | MODIFY | @raphaelperrut | Atualizar membership/counts 2.11 e 3.2, sem mudar a ordem do DAG | DP-01 GEO-3205 | NO | S |
| 20 | /10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Transferir GEO-3205 e projetar bindings aplicáveis; preservar única closure de cada Issue | MODEL | NO | S |
| 21 | /10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Fonte de bindings derivados e projeção de dependências B; remover DP-03 e restringir applicability MULTI | MODEL | NO | S |
| 22 | /10-audit/validate_phase_b.py | MODIFY | @raphaelperrut | Comparar fonte/Issue/bindings, contagens por modo e ciclos via checker compartilhado | VALIDATION | NO | V |
| 23 | /10-audit/validate_phase_f.py | MODIFY | @raphaelperrut | Verificar projeções/closure e identidade canonical versus supplemental; reutilizar checker | FILE_PLAN_IDENTITY | NO | V |
| 24 | /10-audit/occurrence_dependencies.py | CREATE | @raphaelperrut | Checker puro compartilhado de bindings, temporalidade, evidence, native projection, Ready e identidade dos planos | VALIDATION | NO | V |
| 25 | /10-audit/tests/test_occurrence_dependencies.py | CREATE | @raphaelperrut | Fixtures em memória cobrindo modos, todas as decisões, temporalidade, identidade e projeções do movimento | VALIDATION | NO | V |
| 26 | /10-audit/tests/test_phase_f_shared_path_validation.py | MODIFY | @raphaelperrut | Adaptar exact headers/bindings e fixtures para supplemental, mantendo collision coverage | FILE_PLAN_IDENTITY | NO | V |
| 27 | /10-audit/PHASE_F_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Projetar B/F por par com bindings; total 386, derivadas 306, sem DP-03 | PROJECTION | NO | P |
| 28 | /10-audit/PHASE_F_FILE_PLAN_MATRIX.csv | MODIFY | @raphaelperrut | Transferir apenas linhas GEO-3205 para @3.2 e review planejado; não adicionar nova linha de runtime | PROJECTION | NO | P |
| 29 | /10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv | MODIFY | @raphaelperrut | Transferir os seis sprint_ids de GEO-3205 | PROJECTION | NO | P |
| 30 | /10-audit/PHASE_F_TECHNICAL_SURFACE_MATRIX.csv | MODIFY | @raphaelperrut | Transferir sprints de GEO-3205 sem alterar modos de superfície | PROJECTION | NO | P |
| 31 | /10-audit/PHASE_F_SPRINT_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Recalcular counts e superfícies afetadas de 2.11 e 3.2 | PROJECTION | NO | P |
| 32 | /10-audit/PHASE_C_SPRINT_CONTEXT_MATRIX.csv | MODIFY | @raphaelperrut | Reconciliar membership e Analysis count de 2.11 e 3.2; nenhum novo contexto | PROJECTION | NO | P |
| 33 | /10-audit/PHASE_F_SPRINT_BY_SPRINT_REPORT.md | MODIFY | @raphaelperrut | Atualizar somente totais correntes B/F e distinguir planos físicos/canônicos | PROJECTION | NO | P |
| 34 | /10-audit/PROFESSIONAL_IMPLEMENTATION_OPERATIONS_REPORT_V4.md | MODIFY | @raphaelperrut | Reconciliar as duas linhas copiadas do Sprint Catalog e apontar para a fonte vigente | PROJECTION | NO | P |
| 35 | /10-audit/phase-b-validation.json | MODIFY | @raphaelperrut | Resultado factual B com novo total/modos; nenhum PASS fabricado | PROJECTION | NO | P |
| 36 | /10-audit/phase-f-validation.json | MODIFY | @raphaelperrut | Resultado factual F com scopes, 230 canonical plans e contagem física separada | PROJECTION | NO | P |
| 37 | /10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json | MODIFY | @raphaelperrut | Reconciliar somente entry B após execução factual, preservando A/C/D/E | PROJECTION | NO | P |
| 38 | /08-delivery/issue-register.csv | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | NO | P |
| 39 | /08-delivery/ISSUE_REGISTER.md | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | NO | P |
| 40 | /08-delivery/SPRINT_INDEX.md | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | NO | P |
| 41 | /manifest.json | MODIFY | @raphaelperrut | Atualizar somente totais afetados: B=80, F-derived=306; manter 230/245/1611/35 | PROJECTION | NO | P |
| 42 | /10-audit/phase-f-reviews/sprint-0-1-preparacao-do-ambiente-estrutura.md | MODIFY | @raphaelperrut | Projetar decisão disponível e bindings iniciais de GEO-0005/GEO-0201 | PROJECTION | NO | P |
| 43 | /10-audit/phase-f-reviews/sprint-0-2-teste-e-validacao-do-ambiente.md | MODIFY | @raphaelperrut | Projetar GEO-0201 → evidence de GEO-0005@0.1 | PROJECTION | NO | P |
| 44 | /10-audit/phase-f-reviews/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md | MODIFY | @raphaelperrut | Remover blocker derivado de GEO-2803 | PROJECTION | NO | P |
| 45 | /10-audit/phase-f-reviews/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md | MODIFY | @raphaelperrut | Projetar enabling evidence de GEO-0801 | PROJECTION | NO | P |
| 46 | /10-audit/phase-f-reviews/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md | MODIFY | @raphaelperrut | Projetar prerequisite backend de GEO-2403 | PROJECTION | NO | P |
| 47 | /10-audit/phase-f-reviews/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md | MODIFY | @raphaelperrut | Retirar GEO-3205, ajustar counts e bindings RC de GEO-2907 | PROJECTION | NO | P |
| 48 | /10-audit/phase-f-reviews/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md | MODIFY | @raphaelperrut | Adicionar E2E de GEO-3205 após GEO-2002 e ajustar counts/superfícies | PROJECTION | NO | P |

Resolved-scope inventory: paths=48; CREATE=2; MODIFY=46; DELETE=0.
Sources/specs/plans=21; validators/tests=5; projections/attestations=22.
Conditional paths=0. Global final path total=UNDETERMINED until T-01/T-02/T-03
are resolved. Physical/canonical Issue and plan counts are not increased.

Final verdict: OCCURRENCE_DEPENDENCY_FILE_PLAN_FAIL_CLOSED.
DP-01, DP-02, DP-03 and the 13 incoming-edge classifications are resolved in
planning, but the full temporal graph still fails and its complete remediation
inventory is not closed. No normative implementation or remote action followed.
