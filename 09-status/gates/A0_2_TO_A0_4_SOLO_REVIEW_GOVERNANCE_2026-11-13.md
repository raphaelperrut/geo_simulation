# A0.2–A0.4 — Solo Review Governance Decision

## Decision

Pre-registered waiver with reduced assurance, approved by the Owner on
2026-11-13 to close `OD-012`.

## Scope

This decision applies exclusively to implementation Pull Requests of sprints
A0.2, A0.3 and A0.4 (`FOUND-*` occurrences assigned to those sprints in the
canonical Phase B/F matrices). It is the successor of
`09-status/gates/A0_1_SOLO_REVIEW_GOVERNANCE_2026-07-18.md` and becomes
applicable only after `A0_1_EXIT` is recorded.

It does not authorize the start of A0.2, which still depends on `A0_1_EXIT`
and on the canonical sprint gates.

## Context

The repository remains in `CURRENT_SINGLE_OWNER_MODE`. No qualified independent
human reviewer is assigned. AI-assisted review and Owner review do not
constitute independent human review. Without this decision, every A0.2 merge
would be blocked once the A0.1 waiver expires.

## Temporary controls

Each A0.2–A0.4 Pull Request requires the same controls as A0.1:

- implementation in a dedicated writer session;
- review in a separate Codex session;
- resolution of all BLOCKER and HIGH findings;
- green mandatory CI;
- reproducible evidence;
- Owner review;
- explicit rollback procedure;
- no pilot or production authorization.

Additional control for persistence, tenancy, migrations, authorization or
contract changes: the Codex review must explicitly cover tenant isolation,
migration rollback and contract compatibility, and findings in those areas are
treated as at least HIGH.

## Evidence classification

- CODEX_REVIEW may be COMPLETED.
- OWNER_REVIEW may be COMPLETED.
- HUMAN_INDEPENDENT_REVIEW remains NOT_EXECUTED or
  WAIVED_BY_OWNER_FOR_A0_2_TO_A0_4_IMPLEMENTATION.
- The waiver must never be represented as PASS.

## Risks accepted

Reduced assurance on design and security defects that a second human would
detect; bus factor of one; review blind spots shared by the author and the
AI-assisted reviewer.

## Sprint exit constraint

`A0_EXIT` requires one of:

1. consolidated review by an independent qualified human reviewer; or
2. explicit Owner risk acceptance at the A0_EXIT gate, documenting the absence
   of independent review, reduced assurance, residual risks and prohibition of
   pilot and production.

## Expiration and rollback

This decision expires at `A0_EXIT`, or earlier when an independent reviewer is
assigned or the Owner revokes it. It does not apply to functional sprints,
pilot or production. Rollback: revoke by recorded Owner decision; PRs merged
under it keep their evidence and are subject to the review chosen at A0_EXIT.
