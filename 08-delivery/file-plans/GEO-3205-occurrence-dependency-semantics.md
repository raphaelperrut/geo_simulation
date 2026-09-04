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
- Previous documentary commits: c559b91abb276bc3e2f2809b3912988ea758c421 and
  721450435e317e77a59303c0b9aecc70574ce37b (head before this continuation).
- Documentary branch: fix/GEO-3205-occurrence-dependency-file-plan.
- Technical/documentary owner of GEO-3205: Analysis, from its canonical file plan.
- Repository CODEOWNERS routing: @raphaelperrut.
- Session: PLANNING with the explicit restricted Owner exception.
- Current authorized write: MODIFY this supplemental file ONLY, followed by one
  documentary commit. No implementation, push, PR or remote mutation is authorized.
- Status: all six problem groups resolved IN PLAN; INVENTORY_STATUS = CLOSED.
- Verdict: OCCURRENCE_DEPENDENCY_FILE_PLAN_READY_FOR_OWNER_AUTHORIZATION.

This revision supersedes the previous FAIL_CLOSED planning decisions and the
19-path / 48-path partial inventories. It closes DP-04, DP-05 and DP-06 after
focused producer/criterion tracing and a complete in-memory graph calculation. It does not supersede the canonical Issue, criteria,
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
Normative delta 0; this is one of four derived removals in the global plan.
After the DP-06 replacement is added, derived pairs total 304.

## DP-04 — GEO-1007 / GEO-0105: decision A

Selected: A — NO_REAL_DEPENDENCY / EARLIER_PRODUCER_EXISTS, specifically
NO_REAL_DEPENDENCY on GEO-0105. No substitute Issue is invented.

Root cause: the flat Phase F edge treated every AI-related application service
as a consumer of future inference/backend ports. AC-GEO-1007-FR-01 instead
requires the Model Manager's own status/config/validation behavior, lazy
loading, CUDA/GDAL/PROJ/checkpoint diagnostics and controlled fallback.
GEO-0105 produces ImageEditBackend, SegmentationBackend, RasterRepository,
TileProvider, AnalysisBackend and VectorizationBackend contracts in 1.1.
None is the producer of model status/configuration or environment diagnostics.

Evidence:

- GEO-1007 spec, canonical FR and its full file/test plans place that behavior
  in 0.2. Its delivery is the AI application Model Manager, its conformance
  tests and a model-manifest evidence output.
- GEO-0105 spec and full file/test plans define backend interfaces/contracts,
  not the diagnostic/loader service. There is no consumer criterion asking
  GEO-1007 to execute an EditJob, segmentation, analysis or vectorization
  through those ports.
- Sprint 0.2 is explicitly environment/diagnostic validation; Sprint 1.1
  defines domain entities and ports. Gates remain 0.2 <- 0.1 and 1.1 <- 0.3.
- The already approved 05-contracts/MODEL_MANIFEST.md supplies the manifest
  validity/fallback/eligibility contract. Contract availability is not a
  claim that future runtime or GEO-0105 is implemented.

Remove the derived, blocking GEO-1007 -> GEO-0105 pair. Keep
GEO-1007@0.2 IMPLEMENTATION_OWNER / closure YES and GEO-0105@1.1 unchanged.
The first valid scheduled delivery is Sprint 06 / legacy 0.2, after its
environment gates. The historical PARCIAL label does not permit skipping any
listed GEO-1007 behavior: actual lazy loading and controlled fallback must
be evidenced; diagnostics must report missing/ineligible checkpoints honestly.
Do not claim successful inference from a fixture or grant execution to an
unverified manifest.

B is unnecessary: no part of those future backend ports is required by this
criterion. C would delay the environment diagnostic solely because of a false
edge. Normative delta 0; derived delta -1; occurrence delta 0.

Exact future writes: /08-delivery/issues/GEO-1007.md and
/08-delivery/test-plans/GEO-1007.md (rows 49–50), plus shared rows 20–27,
33, 36, 41 and 43. The producer spec/plans, the original consumer file plan,
Sprint 0.2/1.1 sources and the 1.1 dossier do not need modification.

## DP-05 — GEO-2705 treated as one two-occurrence delivery

The canonical FR AC-GEO-2705-FR-01 covers CRS, rotation, antimeridian/polar,
ROI sizes, GeoTIFF writer and fallback. Its historical Sprint 0.2 prefix must
be interpreted with the existing approved Phase B resolution, occurrence
matrix and file/test-plan gates: @0.2 is SMOKE_BASELINE; @1.11 is HARNESS_OWNER
and the sole closure. Do not turn the smoke into full product integration or
weaken the final acceptance matrix.

### Five existing prerequisites and criterion mapping

All five current pairs are PHASE_F_DERIVED_EXECUTION, blocking when applicable;
none is among the 79 Phase B normative pairs. They are currently copied into
both consumer occurrences.

| Producer | Producer occurrence / visual Sprint | Capability | Criterion mapping and actual applicability |
|---|---|---|---|
| GEO-0501 | @1.5 / Sprint 12 | GeoTIFF reading: CRS, transform, bounds, nodata, bands and preview | FR-01 georeferencing/ROI fixtures; product integration @1.11, not environment smoke @0.2 |
| GEO-0503 | @1.5 / Sprint 12 | Pixel-coordinate conversion with EPSG tests and documented tolerance | FR-01 CRS/rotation/ROI-coordinate cases; product integration @1.11 only |
| GEO-0505 | @1.5 / Sprint 12 | Composed GeoTIFF writing preserving CRS/transform/resolution/nodata | FR-01 writer/georeference and failure-path checks; product integration @1.11 only |
| GEO-2302 | @1.11 / Sprint 18 | Permitted-source composed GeoTIFF export with real EPSG | FR-01 capture/export integration and writer output; @1.11 after producer closure |
| GEO-2303 | @2.8 / Sprint 27 | COG export, overviews, compression and window reading | No FR requires a COG output or window/overview conformance; false prerequisite for both occurrences |

The scopes above come from the exact producer occurrence rows and the consumer
criterion, not just the Issue names. A GeoTIFF test does not by itself require
the distinct later COG exporter.

### Occurrence 0.2: decision A

Selected: A — NO_REAL_DEPENDENCY / EARLIER_PRODUCER_EXISTS, specifically
NO_REAL_DEPENDENCY of the smoke occurrence on the five future deliveries.

The existing Phase B resolution says the early occurrence creates a partial
smoke harness to validate the environment. Its tests can use controlled files
and the installed GDAL/PROJ/Rasterio environment to check that the harness,
fixtures and diagnostics function. This is actual environment evidence, not
evidence that future product readers/writers/exporters passed integration.
It cannot close the canonical FR's full product obligation or the Issue.

Remove all five bindings from @0.2. Retain four canonical pairs with explicit
consumer scope @1.11; remove the GEO-2303 pair entirely.
Preserve @0.2 and its evidence destination, role and closure_authority=NO.
No new prerequisite, scope expansion or earlier product implementation is needed.

### Occurrence 1.11: decision A

Selected: A — NO_REAL_DEPENDENCY / EARLIER_PRODUCER_EXISTS.
GEO-2303 has no earlier occurrence, but its COG capability is not required.
The actual GeoTIFF exporter is already GEO-2302@1.11, a retained prerequisite;
GEO-0505@1.5 supplies the base composed writer. No duplicate edge is added.

Keep ISSUE_CLOSURE bindings for GEO-0501, GEO-0503, GEO-0505 and GEO-2302
at @1.11. Remove GEO-2705 -> GEO-2303. Do not change its mode to an invented
early evidence binding, move the harness to 2.8, or remove writer/fallback
negative tests. Later COG-specific acceptance remains owned by GEO-2303.

The four retained pairs are native_projectable=NO for the canonical Issue:
they apply only to its final occurrence and must not block its earlier smoke.
Their mode stays ISSUE_CLOSURE; applicability is the missing dimension.
No B or C is needed for either occurrence.

Global DP-05 delta: normative 0; derived canonical pairs -1; four applicability
restrictions; occurrence moves 0; closure stays GEO-2705@1.11. First scheduled
smoke remains Sprint 06; full harness remains Sprint 18 after its four producers.

Exact future writes: rows 51–52 (consumer spec/test plan), 55 (1.11 dossier)
and shared rows 20–27, 33, 36, 41, 43. Its existing file plan, runtime test
destination, Sprint sources and all five producer specs/plans remain unchanged.

## DP-06 — GEO-2805 / GEO-2802: decision A

Selected: A — NO_REAL_DEPENDENCY / EARLIER_PRODUCER_EXISTS, using the
earlier real export-publication capability, not deleting protection.

Root cause: the Phase F edge attached sensitive-template governance to the
later operational export-blocking package GEO-2802@2.10. Its scope includes
source permissions, second acceptance, audit and product/UI integration across
exporters including COG. That full later delivery is not the producer of the
minimum already required export-publication gate.

AC-GEO-2805-FR-01 requires synthetic labeling, configurable human review,
allowed/blocked policy, and server-side denial without mandatory metadata or
approval. The actual earlier prerequisite is GEO-2304@1.11 MVP_BASELINE:
the mandatory fail-closed export gate and minimum provenance/Artifact/
DeliveryManifest chain. Its closure @2.8 remains independent.

Evidence and responsibility boundaries:

- GEO-2805's approved objective, full test plan and integration oracle require
  deny-by-default, isolation and audit trail, not a later UI as the only guard.
- GEO-2802's spec/file/test plans identify its distinct full operational scope
  in 2.10; there is no earlier GEO-2802 occurrence to invent.
- GEO-2304 spec and test plan explicitly assign the minimum export gate to
  @1.11; PROV-FR-02 requires failure to prevent publication. The 1.11 dossier
  requires the negative export demo; @2.8 retains interoperability/recovery/
  robustness and per-format hardening.
- 05-contracts/PROVIDER_POLICY.md forbids a denied capability regardless of
  acceptance. TEMPLATE_LIFECYCLE.md section 5 requires metadata, human review,
  scope, policy and explicit approval. QUALITY_GATE.md prohibits automatic
  sensitive publication without explicit policy. These existing obligations
  are preserved; none is postponed to 2.10.
- GEO-2805 owns applying the template-specific approval/policy restriction.
  GEO-2304 supplies the export gate, not the human approval itself. Existing
  derived prerequisites GEO-1607@2.2, GEO-2803@1.4 and GEO-2804@1.4 remain.
  Source restrictions of the already existing export stack also remain.
- The existing GEO-2304 producer file plan names
  /contexts/processing/application/geo_2304_synthetic_export_provenance.py and
  /10-audit/evidence/GEO-2304/1.11/review.json. Reuse the existing pipeline;
  no alternate exporter or new runtime file is proposed.

Replace derived GEO-2805 -> GEO-2802 with derived
GEO-2805@2.2 -> GEO-2304@1.11, mode OCCURRENCE_EVIDENCE, native_projectable=NO.
Require review evidence for the scoped gate, its PROV-FR-02 negative results
and reconciled artifact/manifest hashes; GEO-2805's own test evidence must
also prove rejection when approval is absent or policy denies, even if valid
provenance exists. Baseline evidence does not make GEO-2304 CLOSED.

First valid Sprint remains Sprint 21 / legacy 2.2, after 1.12 and A0.3 and
the same-Sprint template quality prerequisite. Preserve GEO-2805@2.2,
GEO-2802@2.10 and both GEO-2304 occurrences. B is unnecessary because the
required slice already exists. C would wrongly postpone required sensitive
template protections until operational hardening.

Normative delta 0; derived -1/+1 (a retarget, not a duplicate); new occurrence
delta 0. This corrects an existing derived execution prerequisite, preserving
its provenance layer rather than silently promoting it into Phase B.

Exact future writes: rows 53–54 (consumer spec/test plan), 56 (2.2 dossier)
and shared rows 20–27, 33, 36, 41. No producer spec/test/file plan, contract,
ADR, Sprint 2.2/2.10 source or 2.10 dossier write is necessary.

### Prior decisions revalidated, not silently changed

DP-01 still moves GEO-3205 to 3.2 with GEO-2002 closure. DP-03 still removes
only the false GEO-2803 -> GEO-2304 pair. GEO-0005/0201, GEO-0801/1003,
GEO-2902/2907 and GEO-2406/2403 retain their scoped decisions.
GEO-2305 still requires GEO-2304 closure @2.8. Adding the different consumer
GEO-2805@2.2 changes the producer-level sentinel aggregate to
OCCURRENCE_EVIDENCE_REQUIRED, not that existing GEO-2305 binding.
No prior criterion, selected producer or closure decision is invalidated.


## Final decisions for the occurrence-aware relations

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
| GEO-2805 | GEO-2304 | @2.2 | @1.11 MVP_BASELINE | OCCURRENCE_EVIDENCE | /10-audit/evidence/GEO-2304/1.11/review.json; minimum export gate, negative PROV-FR-02, Artifact/DeliveryManifest | NO |

Only GEO-1003 -> GEO-0801 is a mode change inside the current 79.
GEO-3205 -> GEO-2002 is the single proposed addition to that normative set.
The retained pairs involving GEO-0005, GEO-2902, GEO-2406 and GEO-2304 stay
in the Phase F-derived execution layer. The DP-06 retarget introduces its
GEO-2805 -> GEO-2304 replacement in that same layer.

Closure authorities preserved: GEO-0005@0.3, GEO-0801@2.3,
GEO-2902@3.4, GEO-2406@2.9, GEO-2304@2.8.
Do not conflate the scope of the consumer's current occurrence with all
capabilities that its producer will eventually deliver.

### Resolving GEO-2304 and GEO-2406

GEO-2304: ISSUE_CLOSURE remains correct for consumer GEO-2305@2.8.
GEO-2305 requires provenance in exported GeoTIFF/COG in the complete-package
outcome of 2.8. GEO-2304@2.8 owns per-format profiles and hardening; its
1.11 minimum safe export baseline is not asserted sufficient for that complete
delivery. Keep closure @2.8. Remove the unrelated GEO-2803 edge under DP-03.
DP-06 additionally uses baseline evidence for GEO-2805; the aggregate sentinel
classification therefore becomes OCCURRENCE_EVIDENCE_REQUIRED.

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
and the 0.1 / 2.11 review projections are inventoried. Both pairs are
native_projectable=NO because a native whole-Issue blocker would incorrectly
block their earlier consumer occurrences. The four DP-05 pairs follow the
same rule: ISSUE_CLOSURE satisfaction does not imply universal applicability.

### ISSUE_CLOSURE bindings with restricted consumer applicability

These six pairs also require occurrence-aware applicability; none is a simple
whole-Issue blocker. All retain their canonical pair once and have
native_projectable=NO. Earlier consumer occurrences have no binding to them.

| Consumer occurrence only | Producer occurrence | Mode | Capability / satisfaction evidence |
|---|---|---|---|
| GEO-0005@0.3 | GEO-0003@0.3 | ISSUE_CLOSURE | ADR ratification/conformance; producer closure review |
| GEO-2907@3.4 | GEO-2901@3.4 | ISSUE_CLOSURE | Large-raster optimization/benchmark; producer closure review |
| GEO-2705@1.11 | GEO-0501@1.5 | ISSUE_CLOSURE | GeoTIFF reader; producer closure review |
| GEO-2705@1.11 | GEO-0503@1.5 | ISSUE_CLOSURE | Pixel-coordinate conversion; producer closure review |
| GEO-2705@1.11 | GEO-0505@1.5 | ISSUE_CLOSURE | Georeferenced composed writer; producer closure review |
| GEO-2705@1.11 | GEO-2302@1.11 | ISSUE_CLOSURE | Permitted-source GeoTIFF export; producer closure review |

For each row, the existing review destination is
/10-audit/evidence/{producer}/{producer-sprint}/review.json, and satisfaction
requires its actual closure evidence plus the mapped criterion/outputs. These
planned evidence destinations are not new documentary writes.

## Completed incoming-edge sentinel: 13 multi-occurrence Issues

Method: the named producer's occurrence scopes and incoming B/F relations.
NO_DEPENDENCY means no incoming direct consumer edge in these matrices, not
absence of its own prerequisites or Sprint gates. Outgoing findings are
resolved separately under DP-05; the classification is explicitly incoming-only.

| Producer | Final classification | Related consumer / reason |
|---|---|---|
| GEO-0004 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-0005 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-0201@0.1 and @0.2; later @1.2 closure binding remains separate |
| GEO-0201 | ISSUE_CLOSURE_CORRECT | API consumers in 1.2 or later need the persistent/versioned API at closure @1.2 |
| GEO-0202 | ISSUE_CLOSURE_CORRECT | Repository/business-schema consumers in 1.2 or later need closure @1.2 |
| GEO-0801 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-1003@1.9; later GEO-0802/0803/0804/0805 and GEO-1801 retain closure semantics |
| GEO-2304 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-2805@2.2 requires baseline @1.11; GEO-2305@2.8 retains closure @2.8 |
| GEO-2406 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-2403@2.9 consumes backend @2.2 |
| GEO-2705 | NO_DEPENDENCY | No incoming B/F edge; outgoing applicability/false COG prerequisite resolved by DP-05 |
| GEO-2902 | OCCURRENCE_EVIDENCE_REQUIRED | GEO-2907@2.11; scale @3.4 separately scoped |
| GEO-2903 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2905 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2906 | NO_DEPENDENCY | No incoming B/F edge |
| GEO-2907 | NO_DEPENDENCY | No incoming B/F edge; its outgoing bindings are recorded above |

Totals: ISSUE_CLOSURE_CORRECT=2; OCCURRENCE_EVIDENCE_REQUIRED=5;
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
projection only when the canonical whole-Issue blocker matches applicability
for every consumer occurrence. A prerequisite scoped only to a later consumer
occurrence is not native-projectable if it would block earlier unrelated work.

OCCURRENCE_EVIDENCE: satisfied by the required occurrence's scoped evidence;
producer Issue CLOSED is neither necessary nor a substitute for missing
artifact evidence. All occurrence-evidence pairs in this plan are
native_projectable=NO. Mixed applicability across occurrences is represented
by multiple bindings using the same two modes, not a third MIXED mode.
A later closure binding cannot justify a native blocker that prolongs an
earlier consumer's prerequisite.

Existing flat derived bindings must not be blindly copied onto every consumer
occurrence. The complete planning overlay below declares defaults and every
exception, including six applicability restrictions. Materialize explicit
bindings from those rules; missing scope fails closed. Derived edges are
included in temporal checks, not exempted to obtain zero cycles.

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
6. Regression fixtures for all six problem groups, four removed derived pairs,
   the DP-06 replacement and six consumer-applicability restrictions.
7. Negative fixtures restore each rejected late binding to demonstrate failure;
   the completed overlay must pass. Native checks also reject later-only
   ISSUE_CLOSURE pairs falsely projected against the whole consumer Issue.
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

## Closed global planning overlay and counts

INVENTORY_STATUS = CLOSED

The selected changes are complete for all known findings. They preserve the
canonical B-versus-F provenance layers. DP-04/05/06 correct derived execution
relations; they do not invent additional Phase B requirements or new Issues.

| Metric | Current | Proposed global result |
|---|---:|---:|
| CURRENT_NORMATIVE_RELATIONS | 79 | — |
| KEEP normative pairs | — | 79 |
| ADD normative pairs | — | 1: GEO-3205 -> GEO-2002 |
| REMOVE normative pairs | — | 0 |
| MODE_CHANGE normative pairs | — | 1: GEO-1003 -> GEO-0801 |
| PROPOSED_FINAL_NORMATIVE | — | 80 |
| ISSUE_CLOSURE normative | Implicit flat schema | 79 |
| OCCURRENCE_EVIDENCE normative | Not represented | 1 |
| CURRENT_NATIVE_PROJECTABLE, semantic | 78 | — |
| NATIVE_PROJECTABLE normative | — | 79 |
| Derived execution pairs | 307 | 304 |
| Derived pairs retained | — | 303 |
| Derived removed / added | — | 4 / 1 |
| Existing derived pairs receiving evidence-mode bindings | — | 3 |
| New derived pair with evidence-mode binding | — | 1: GEO-2805 -> GEO-2304 |
| Pairs with later-only consumer applicability | — | 6, all derived |
| Total B/F canonical pairs | 386 | 384 |
| Total applicable occurrence bindings | — | 408: 402 ISSUE_CLOSURE + 6 OCCURRENCE_EVIDENCE |
| Derived native-eligible pairs, not mandated remote projection | — | 294 |
| Combined native-eligible pairs, not a remote-edge target | — | 373 |
| New producer occurrences | 0 | 0 |
| Occurrence moves | — | 1: GEO-3205 2.11 -> 3.2 |
| Net occurrence-count change | — | 0 |

The four removed derived pairs are GEO-2803/2304, GEO-1007/0105,
GEO-2705/2303 and GEO-2805/2802. Add the replacement GEO-2805/2304.
Thus 307 - 4 + 1 = 304; 79 + 1 = 80; 80 + 304 = 384.
The two canonical pairs with both early evidence and later closure bindings
are not counted twice. Six evidence bindings belong to five distinct pairs,
only one of which is Phase B normative.

CURRENT_NATIVE_PROJECTABLE=78 excludes the known early GEO-1003 prerequisite
from the 79 current normative pairs. This is a semantic calculation, not a
remote audit. The user-supplied baseline of 79 remote native blockers is
unchanged. An eligible derived relation is not automatically a mandated
GitHub dependency. No total of 79 remote edges is treated as an invariant.

Preserved counts: FOUND=56; GEO=174; canonical=230; occurrences=245;
criteria=1611; Sprints=35; duplicate IDs=0; closure authorities=230;
canonical file plans=230; physical plans=231; supplemental plans=1.
The file-plan matrix retains 2007 rows: moving GEO-3205 does not add runtime
paths. Its six criterion assignments move without changing their IDs or text.

### Deterministic overlay used for the in-memory calculation

This JSON is reproducible planning input inside the supplemental document,
NOT a replacement production source, schema or authorization. It gives an
exhaustive delta over the baseline matrices. For every retained/new pair,
resolve the producer's unique closure and all consumer occurrences by default;
then apply every exception below. New production CSV bindings must materialize
these choices explicitly rather than treating absent scope as satisfaction.

<!-- PLANNED_DEPENDENCY_OVERLAY_START -->
```json
{
  "baseline": "68b9521066f63c748b400236b8c3f5912987d9f0",
  "normative_add": [
    [
      "GEO-3205",
      "GEO-2002"
    ]
  ],
  "normative_remove": [],
  "derived_remove": [
    [
      "GEO-2803",
      "GEO-2304"
    ],
    [
      "GEO-1007",
      "GEO-0105"
    ],
    [
      "GEO-2705",
      "GEO-2303"
    ],
    [
      "GEO-2805",
      "GEO-2802"
    ]
  ],
  "derived_add": [
    [
      "GEO-2805",
      "GEO-2304"
    ]
  ],
  "occurrence_moves": [
    {
      "issue_id": "GEO-3205",
      "from": "2.11",
      "to": "3.2"
    }
  ],
  "default_dependency_mode": "ISSUE_CLOSURE",
  "default_consumer_scope": "ALL_EXISTING_CONSUMER_OCCURRENCES",
  "default_producer_scope": "UNIQUE_CLOSURE_AUTHORITY",
  "occurrence_evidence": [
    {
      "blocked_occurrence": "GEO-0201@0.1",
      "depends_on": "GEO-0005",
      "required_blocker_occurrence": "GEO-0005@0.1"
    },
    {
      "blocked_occurrence": "GEO-0201@0.2",
      "depends_on": "GEO-0005",
      "required_blocker_occurrence": "GEO-0005@0.1"
    },
    {
      "blocked_occurrence": "GEO-1003@1.9",
      "depends_on": "GEO-0801",
      "required_blocker_occurrence": "GEO-0801@1.9"
    },
    {
      "blocked_occurrence": "GEO-2907@2.11",
      "depends_on": "GEO-2902",
      "required_blocker_occurrence": "GEO-2902@2.11"
    },
    {
      "blocked_occurrence": "GEO-2403@2.9",
      "depends_on": "GEO-2406",
      "required_blocker_occurrence": "GEO-2406@2.2"
    },
    {
      "blocked_occurrence": "GEO-2805@2.2",
      "depends_on": "GEO-2304",
      "required_blocker_occurrence": "GEO-2304@1.11"
    }
  ],
  "consumer_scope_overrides": [
    {
      "issue_id": "GEO-0005",
      "depends_on": "GEO-0003",
      "blocked_occurrences": [
        "GEO-0005@0.3"
      ]
    },
    {
      "issue_id": "GEO-2907",
      "depends_on": "GEO-2901",
      "blocked_occurrences": [
        "GEO-2907@3.4"
      ]
    },
    {
      "issue_id": "GEO-2705",
      "depends_on": "GEO-0501",
      "blocked_occurrences": [
        "GEO-2705@1.11"
      ]
    },
    {
      "issue_id": "GEO-2705",
      "depends_on": "GEO-0503",
      "blocked_occurrences": [
        "GEO-2705@1.11"
      ]
    },
    {
      "issue_id": "GEO-2705",
      "depends_on": "GEO-0505",
      "blocked_occurrences": [
        "GEO-2705@1.11"
      ]
    },
    {
      "issue_id": "GEO-2705",
      "depends_on": "GEO-2302",
      "blocked_occurrences": [
        "GEO-2705@1.11"
      ]
    }
  ]
}
```
<!-- PLANNED_DEPENDENCY_OVERLAY_END -->

Every required evidence occurrence above is an existing non-closing producer
occurrence. The source matrix continues to own its role, capability and closure
authority. Earlier producer evidence does not close that Issue.

### Temporal reconstruction and proof

The read-only calculation uses B/F relation sets, occurrence rows and the Sprint
matrix. It does not reread all Issue specifications or execute Phase B/F.

1. Cross-check the 79 normative pairs against the canonical B source.
2. Apply the exact pair deltas and the single occurrence move above.
3. Resolve all 384 pairs into the 408 explicit occurrence bindings.
4. Add a closure prerequisite from each canonical closing occurrence to all
   its earlier occurrences; preserve exactly one closing occurrence per Issue.
5. Build Sprint start/done nodes. A start requires every predecessor Sprint
   done; Sprint done requires all its assigned occurrences and its own start;
   each occurrence requires its own Sprint start.
6. Add all B/F occurrence bindings to this composed graph and detect strongly
   connected components, including self-edges. Check producer-after-consumer
   ordering independently. Do not omit derived edges or same-Sprint order.
7. Repeat cycle detection for normative Issue-only, all B/F Issue-only,
   occurrence-only (including earlier-occurrence closure obligations), and
   Sprint-only graphs.

In-memory result:

| Graph / invariant | Result |
|---|---:|
| Normative Issue cycles | 0 |
| All B/F Issue cycles | 0 |
| Occurrence cycles | 0 |
| Sprint cycles | 0 |
| Occurrence+gate cyclic components | 0 |
| Producer-after-consumer bindings | 0 |
| Missing producer/consumer occurrences | 0 |
| Invalid/multiple closure authorities | 0 |

Baseline input SHA-256 values:

| Existing source | SHA-256 |
|---|---|
| 10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv | dfd89dbccbe6d9f8b93fbb22a798df1b05bc0bed2e8e9d9666a654d3b6886e97 |
| 10-audit/PHASE_F_DEPENDENCY_MATRIX.csv | 4d657d0cb18fe5df39b662aefd93dcc8511859e527b4f7758761a728be2a6f43 |
| 10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv | 64eade5aa8467de40b395df8cea6b099d749ac1295eb396b9bdf09ae0daa3ea4 |
| 10-audit/PHASE_B_SPRINT_MATRIX.csv | 6a2bca39080bf200bf65ed75c9718ba5e212d21cfa79dd924ba94a524b4d7d77 |

The preceding documentary commit's two temporal components are eliminated by
DP-04/05/06, not waived. Existing sources still contain the old defects until a
separately authorized implementation. A planned zero is not a current
source/projection PASS and not evidence that a dependency is already satisfied.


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

The previous 48 paths were revalidated against the selected solutions: all
remain needed for DP-01/02/03, the existing multi-occurrence corrections,
shared model/validation, and the Sprint move's projections. Eight additional
paths are necessary: three consumer specs, three consumer test plans, and two
Sprint review dossiers for DP-04/05/06. No producer move or new slice was chosen,
so producer specs/plans and additional Sprint source/catalog writes are excluded.
The F Issue matrix is classified by its authoritative derived-source fields,
not wholly as a projection. All 56 rows are unconditional for the chosen plan;
there is no unresolved A/B/C union or future path placeholder.

Excluded writes: no producer spec changes for GEO-0801, GEO-2304, GEO-2406,
GEO-2902, GEO-2001/2002/2003, GEO-0105, GEO-0501/0503/0505, GEO-2302/2303
or GEO-2802; no ADR/contract migration; no runtime fixture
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

Execution record for this continuation: Windows / Python 3.12, read-only inline
python -B -c checks; graph input/overlay and scoped file/owner checks only.
At 2026-09-03T20:53:28-03:00, the graph reproduction and inventory checks both
returned exit 0. Results: all five graph variants acyclic, zero future bindings,
230 unique closure authorities, eight of eight negative binding restorations
detected; 56 unique inventory paths (54 existing MODIFY / 2 absent CREATE),
82 literal path references resolved to existing files or explicitly planned
CREATE/delivery/evidence paths, owners matched, 13 sentinel entries, exact
230 canonical-plan/Issue set equality, 231 physical plans, zero untracked files
and supplement-only diff against 721450435e317e77a59303c0b9aecc70574ce37b.
git diff --check returned exit 0. Planned delivery/evidence references were
checked against the existing canonical file-plan matrix, not reported as
already-created artifacts. The final delivery records the documentary commit.
No validation command refreshed or wrote a matrix/result file in this step.

Preflight rechecked: main and origin main are
68b9521066f63c748b400236b8c3f5912987d9f0; only main and this documentary worktree
are active; no open PR was returned; collision register has no supplemental-path
entry. Initial sandbox remote access was denied; the authorized read-only retry
succeeded. No remote mutation, new branch, agent writer or Issue was created.

Rollback before integration: revert only this documentary commit in a dedicated
reviewed change or discard the isolated documentary branch without touching main.
Never rewrite main or delete evidence. After integration, use a reviewed revert.
This planning exception expires at delivery of the document and report.

## AUTHORIZED IMPLEMENTATION OPERATIONS — PENDING OWNER APPROVAL

STATUS: DISCOVERED, NOT YET AUTHORIZED FOR WRITE

INVENTORY_STATUS = CLOSED

NONE of these operations is authorized by the current planning exception.
Every row requires explicit Owner approval; approval of this supplement's
content alone is not execution authorization. All rows are required by the
selected global solution; none is conditional and none is DELETE.

S = source/spec/plan, including authoritative fields of mixed matrices.
V = validators/tests. P = affected projections/results/attestations.
Every path also has CODEOWNERS routing @raphaelperrut.
The Owner approval requirement applies equally to role-owned and handle-owned
paths; it does not invent independent review or transfer semantic ownership.

| # | Path | Operation | Owner | Reason | Required by | Class |
|---|---|---|---|---|---|---|
| 1 | /03-architecture/REQUIREMENT_DEPENDENCY_DAG.md | MODIFY | @raphaelperrut | Definir escopos, satisfação, contagens e a emenda de alocação sem inverter gates de Sprint | MODEL | S |
| 2 | /04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md | MODIFY | @raphaelperrut | Definir native-projectability e Ready; projeção futura de Sprint 32 sem operação remota | MODEL | S |
| 3 | /02-product/SPRINT_OUTCOMES_CATALOG.md | MODIFY | @raphaelperrut | Transferir GEO-3205 de 2.11 para 3.2 e explicitar limite do RC | DP-01 GEO-3205 | S |
| 4 | /08-delivery/issues/GEO-3205.md | MODIFY | Analysis | Emendar occurrence para 3.2 e registrar GEO-2002 como prerequisite de closure | DP-01 GEO-3205 | S |
| 5 | /08-delivery/issues/GEO-1003.md | MODIFY | AI | Exigir GEO-0801@1.9 por evidence sem closure @2.3 | DP-02 GEO-1003/GEO-0801 | S |
| 6 | /08-delivery/issues/GEO-2803.md | MODIFY | Catalog | Remover prerequisite derivada de export/audit package; preservar AC de metadados | DP-03 GEO-2803/GEO-2304 | S |
| 7 | /08-delivery/issues/GEO-0201.md | MODIFY | PLATFORM | Vincular a decisão @0.1 nas occurrences iniciais e conformance @0.3 na entrega @1.2 | MULTI | S |
| 8 | /08-delivery/issues/GEO-0005.md | MODIFY | PLATFORM | Restringir ratificação GEO-0003 à CONFORMANCE_REVIEW @0.3; não bloquear DECISION_OWNER @0.1 | MULTI | S |
| 9 | /08-delivery/issues/GEO-2907.md | MODIFY | Raster | RC consome GEO-2902@2.11; closure/otimização GEO-2901 só se aplicam à extensão @3.4 | MULTI | S |
| 10 | /08-delivery/issues/GEO-2403.md | MODIFY | AI | Vincular biblioteca backend GEO-2406@2.2 sem exigir a extensão de UI @2.9 | MULTI | S |
| 11 | /08-delivery/test-plans/GEO-3205.md | MODIFY | QA | Transferir gate de occurrence e rastrear evidência numérica do produtor selecionado | DP-01 GEO-3205 | S |
| 12 | /08-delivery/test-plans/GEO-1003.md | MODIFY | QA | Formalizar o oráculo de satisfação com GEO-0801 OPEN e slice concluída | DP-02 GEO-1003/GEO-0801 | S |
| 13 | /08-delivery/file-plans/GEO-3205.md | MODIFY | Analysis | Transferir occurrence e path de review planejado para 3.2, preservando paths de testes runtime | DP-01 GEO-3205 | S |
| 14 | /08-delivery/sprints/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md | MODIFY | @raphaelperrut | Remover alocação corrente de GEO-3205, ajustar contagens/DDD e delimitar RC; preservar trecho histórico | DP-01 GEO-3205 | S |
| 15 | /08-delivery/sprints/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md | MODIFY | @raphaelperrut | Adicionar GEO-3205 após cálculo, ajustar contagens/DDD e demonstração E2E | DP-01 GEO-3205 | S |
| 16 | /10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Adicionar metadados de satisfação; converter DP-02 e adicionar somente GEO-3205 → GEO-2002 | MODEL | S |
| 17 | /10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv | MODIFY | @raphaelperrut | Transferir somente os seis sprint_ids de GEO-3205, sem criar/remover/redefinir critérios | DP-01 GEO-3205 | S |
| 18 | /10-audit/PHASE_B_ISSUE_MATRIX.csv | MODIFY | @raphaelperrut | Transferir sprints de GEO-3205, mantendo identidade, requisitos e prioridade | DP-01 GEO-3205 | S |
| 19 | /10-audit/PHASE_B_SPRINT_MATRIX.csv | MODIFY | @raphaelperrut | Atualizar membership/counts 2.11 e 3.2, sem mudar a ordem do DAG | DP-01 GEO-3205 | S |
| 20 | /10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Transferir GEO-3205 e projetar bindings aplicáveis; preservar única closure de cada Issue | MODEL | S |
| 21 | /10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Fonte de bindings derivados: quatro remoções, retarget DP-06 e seis pares com applicability restrita; projetar Fase B | MODEL | S |
| 22 | /10-audit/validate_phase_b.py | MODIFY | @raphaelperrut | Comparar fonte/Issue/bindings, contagens por modo e ciclos via checker compartilhado | VALIDATION | V |
| 23 | /10-audit/validate_phase_f.py | MODIFY | @raphaelperrut | Verificar projeções/closure e identidade canonical versus supplemental; reutilizar checker | FILE_PLAN_IDENTITY | V |
| 24 | /10-audit/occurrence_dependencies.py | CREATE | @raphaelperrut | Checker puro compartilhado de bindings, temporalidade, evidence, native projection, Ready e identidade dos planos | VALIDATION | V |
| 25 | /10-audit/tests/test_occurrence_dependencies.py | CREATE | @raphaelperrut | Fixtures em memória para DP-01 a DP-06, regras exaustivas do overlay, temporalidade composta, Ready, native scopes e identidade dos planos | VALIDATION | V |
| 26 | /10-audit/tests/test_phase_f_shared_path_validation.py | MODIFY | @raphaelperrut | Adaptar exact headers/bindings e fixtures para supplemental, mantendo collision coverage | FILE_PLAN_IDENTITY | V |
| 27 | /10-audit/PHASE_F_DEPENDENCY_MATRIX.csv | MODIFY | @raphaelperrut | Projetar 80 relações B e 304 derivadas, 384 pares totais, com bindings e native-projectability | PROJECTION | P |
| 28 | /10-audit/PHASE_F_FILE_PLAN_MATRIX.csv | MODIFY | @raphaelperrut | Transferir apenas linhas GEO-3205 para @3.2 e review planejado; não adicionar nova linha de runtime | PROJECTION | P |
| 29 | /10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv | MODIFY | @raphaelperrut | Transferir os seis sprint_ids de GEO-3205 | PROJECTION | P |
| 30 | /10-audit/PHASE_F_TECHNICAL_SURFACE_MATRIX.csv | MODIFY | @raphaelperrut | Transferir sprints de GEO-3205 sem alterar modos de superfície | PROJECTION | P |
| 31 | /10-audit/PHASE_F_SPRINT_REVIEW_MATRIX.csv | MODIFY | @raphaelperrut | Recalcular counts e superfícies afetadas de 2.11 e 3.2 | PROJECTION | P |
| 32 | /10-audit/PHASE_C_SPRINT_CONTEXT_MATRIX.csv | MODIFY | @raphaelperrut | Reconciliar membership e Analysis count de 2.11 e 3.2; nenhum novo contexto | PROJECTION | P |
| 33 | /10-audit/PHASE_F_SPRINT_BY_SPRINT_REPORT.md | MODIFY | @raphaelperrut | Atualizar totais B/F, bindings/escopos e distinguir planos físicos/canônicos | PROJECTION | P |
| 34 | /10-audit/PROFESSIONAL_IMPLEMENTATION_OPERATIONS_REPORT_V4.md | MODIFY | @raphaelperrut | Reconciliar as duas linhas copiadas do Sprint Catalog e apontar para a fonte vigente | PROJECTION | P |
| 35 | /10-audit/phase-b-validation.json | MODIFY | @raphaelperrut | Resultado factual B com novo total/modos; nenhum PASS fabricado | PROJECTION | P |
| 36 | /10-audit/phase-f-validation.json | MODIFY | @raphaelperrut | Resultado factual F com scopes, 230 canonical plans e contagem física separada | PROJECTION | P |
| 37 | /10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json | MODIFY | @raphaelperrut | Reconciliar somente entry B após execução factual, preservando A/C/D/E | PROJECTION | P |
| 38 | /08-delivery/issue-register.csv | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | P |
| 39 | /08-delivery/ISSUE_REGISTER.md | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | P |
| 40 | /08-delivery/SPRINT_INDEX.md | MODIFY | @raphaelperrut | Reconciliar alocação corrente de GEO-3205 em 3.2 | PROJECTION | P |
| 41 | /manifest.json | MODIFY | @raphaelperrut | Atualizar B=80, F-derived=304, total=384 e contagens de modos/projetabilidade; manter 230/245/1611/35 | PROJECTION | P |
| 42 | /10-audit/phase-f-reviews/sprint-0-1-preparacao-do-ambiente-estrutura.md | MODIFY | @raphaelperrut | Projetar decisão disponível e bindings iniciais de GEO-0005/GEO-0201 | PROJECTION | P |
| 43 | /10-audit/phase-f-reviews/sprint-0-2-teste-e-validacao-do-ambiente.md | MODIFY | @raphaelperrut | Projetar evidence de GEO-0005@0.1; retirar GEO-0105 de GEO-1007 e prerequisites tardias do smoke GEO-2705 | PROJECTION | P |
| 44 | /10-audit/phase-f-reviews/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md | MODIFY | @raphaelperrut | Remover blocker derivado de GEO-2803 | PROJECTION | P |
| 45 | /10-audit/phase-f-reviews/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md | MODIFY | @raphaelperrut | Projetar enabling evidence de GEO-0801 | PROJECTION | P |
| 46 | /10-audit/phase-f-reviews/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md | MODIFY | @raphaelperrut | Projetar prerequisite backend de GEO-2403 | PROJECTION | P |
| 47 | /10-audit/phase-f-reviews/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md | MODIFY | @raphaelperrut | Retirar GEO-3205, ajustar counts e bindings RC de GEO-2907 | PROJECTION | P |
| 48 | /10-audit/phase-f-reviews/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md | MODIFY | @raphaelperrut | Adicionar E2E de GEO-3205 após GEO-2002 e ajustar counts/superfícies | PROJECTION | P |
| 49 | /08-delivery/issues/GEO-1007.md | MODIFY | AI | Remover requisito derivado de ports GEO-0105 e explicitar diagnóstico/gestão local sem ampliar AC | DP-04 GEO-1007/GEO-0105 | S |
| 50 | /08-delivery/test-plans/GEO-1007.md | MODIFY | QA | Rastrear AC de diagnóstico, lazy loading e fallback real ao contrato de manifest vigente, sem exigir os ports posteriores | DP-04 GEO-1007/GEO-0105 | S |
| 51 | /08-delivery/issues/GEO-2705.md | MODIFY | Raster | Aplicar quatro prerequisites somente a @1.11 e remover Export COG; manter smoke @0.2 e closure @1.11 | DP-05 GEO-2705 | S |
| 52 | /08-delivery/test-plans/GEO-2705.md | MODIFY | QA | Distinguir evidence de smoke real versus integração completa; não exigir COG nem declarar smoke como closure | DP-05 GEO-2705 | S |
| 53 | /08-delivery/issues/GEO-2805.md | MODIFY | Catalog | Trocar blocker derivado GEO-2802 por evidence do export gate GEO-2304@1.11; preservar aprovação e policy server-side | DP-06 GEO-2805/GEO-2802 | S |
| 54 | /08-delivery/test-plans/GEO-2805.md | MODIFY | QA | Vincular baseline de export, exigir testes negativos de metadata/aprovação/policy e provar produtor OPEN sem bypass | DP-06 GEO-2805/GEO-2802 | S |
| 55 | /10-audit/phase-f-reviews/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md | MODIFY | @raphaelperrut | Remover GEO-2303 do harness final; projetar quatro prerequisites de closure aplicáveis a @1.11 | PROJECTION | P |
| 56 | /10-audit/phase-f-reviews/sprint-2-2-edit-case-registry-e-template-compiler.md | MODIFY | @raphaelperrut | Projetar GEO-2805 → GEO-2304@1.11 OCCURRENCE_EVIDENCE, preservando demais gates | PROJECTION | P |

Global inventory: paths=56; CREATE=2; MODIFY=54; DELETE=0.
Sources/specs/plans=27; validators/tests=5; projections/attestations=24.
Conditional paths=0. INVENTORY_STATUS = CLOSED.
No canonical count or runtime path is added.

Final verdict: OCCURRENCE_DEPENDENCY_FILE_PLAN_READY_FOR_OWNER_AUTHORIZATION.
DP-01 through DP-06 are resolved in planning; the complete proposed
occurrence+gate graph is acyclic. Only this supplement changes now.
Implementation, source/projection regeneration, remote dependencies, push and
PR remain unauthorized. Next responsible party: Owner for explicit approval
of this exact implementation inventory; independent review remains separate.
