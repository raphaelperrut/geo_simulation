# A0.1 — Solo Review Governance Decision

## Decision

Temporarily approved with reduced assurance.

## Scope

This decision applies exclusively to implementation Pull Requests belonging
to sprint A0.1.

## Context

No qualified independent human reviewer is currently assigned to the
project.

AI-assisted review and Owner review do not constitute independent human
review.

## Temporary controls

Each A0.1 Pull Request requires:

- implementation in a dedicated session;
- review in a separate Codex session;
- resolution of all BLOCKER and HIGH findings;
- green mandatory CI;
- reproducible evidence;
- Owner review;
- deferred Owner re-review;
- explicit rollback procedure;
- no pilot or production authorization.

## Evidence classification

- CODEX_REVIEW may be COMPLETED.
- OWNER_REVIEW may be COMPLETED.
- OWNER_DEFERRED_REVIEW may be COMPLETED.
- HUMAN_INDEPENDENT_REVIEW remains NOT_EXECUTED or
  WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION.
- The waiver must never be represented as PASS.

## Sprint exit constraint

Completion of individual implementation Pull Requests does not automatically
authorize A0_1_EXIT.

A0_1_EXIT requires one of:

1. consolidated review by an independent qualified human reviewer; or
2. explicit Owner risk acceptance at the sprint gate, documenting the
   absence of independent review, reduced assurance, residual risks and
   prohibition of pilot and production.

## Expiration

This temporary decision expires at A0_1_EXIT and does not automatically
apply to A0.2, pilot or production.