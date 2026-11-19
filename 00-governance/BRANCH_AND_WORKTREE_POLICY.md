# Branch, Worktree, Concurrency, and Ownership Policy

- **Status:** NORMATIVE
- **Issue:** `FOUND-0011@A0.1`
- **Scope owner:** PLATFORM (cross-context capability; not a Bounded Context)
- **Operating mode:** `CURRENT_SINGLE_OWNER_MODE`

## 1. Purpose

This policy prevents overlapping writes to central repository files by defining
portable rules for branches, worktrees, concurrency preflight, ownership,
review isolation, evidence, and rollback.

## 2. Scope

This policy applies to every human or automated change in this repository.
Historical branches do not need retroactive renaming. New branches, new
worktrees, and new write sessions MUST comply. Product domain ownership remains
defined by the Phase C matrices and `FOUND-0003`; this policy does not redefine
Bounded Contexts or data ownership.

## 3. Normative language

The terms `MUST` and `MUST NOT` express mandatory requirements. `SHOULD` and
`SHOULD NOT` express defaults that require a recorded reason when not followed.
`MAY` expresses a permitted option. Operational `FAIL_CLOSED` is limited to
security/secrets/permissions, removal of functionality, `.github/workflows`,
and new product or architecture decisions (ADR-083). Other documentary
divergences MUST be corrected using issue > file plan > test plan; validation
and integration gates still require factual passing evidence.

## 4. Definitions

- **Work ID:** `FOUND-NNNN`, `GEO-NNNN`, or `ADR-NNN`.
- **Writer:** the single human or agent authorized to modify a worktree.
- **Reviewer:** a separate review session or person that does not write as the
  implementation writer while reviewing.
- **Central file:** a path whose change can affect multiple issues, contexts,
  agents, or pipelines.
- **Serialization:** ordered, non-overlapping writes to a shared path.
- **Published branch:** a branch after its first push to any shared remote.
- **Clean worktree:** no staged, unstaged, relevant untracked, or relevant
  ignored changes.
- **Collision:** planned or actual overlap between two write scopes.

## 5. Roles and responsibilities

- The **Owner** authorizes scope, exceptions, residual risk, and rollback.
- The **issue owner** confirms the work ID, dependencies, file plan, and
  acceptance criteria.
- The **implementation owner/writer** runs the preflight, owns one branch and
  one worktree, preserves scope, executes validation, and records evidence.
- The **Tech Lead** is consulted for central-file ordering, architecture, and
  collision resolution.
- **QA/reviewer** verifies tests, negative cases, evidence, scope, and findings
  in a separate session.
- The **Integrator** verifies the final diff and merge gates and performs the
  approved integration operation.

These are operational roles, not GitHub handles. `CODEOWNERS` MUST contain only
real GitHub users or teams.

## 6. Branch taxonomy

The only human branch prefixes are:

| Prefix | Intended change |
|---|---|
| `foundation` | foundational repository or architecture work |
| `feat` | approved product capability |
| `fix` | defect or hotfix |
| `docs` | documentation-only change |
| `chore` | maintenance without product behavior |
| `adr` | architecture decision record |
| `spike` | time-bounded investigation |

`main` is the only permanent branch. Human branches MUST contain a work ID.

## 7. Branch naming grammar

Human branch names MUST use:

```text
<prefix>/<work-id>-<slug>
```

They MUST match:

```regex
^(foundation|feat|fix|docs|chore|adr|spike)/(FOUND-[0-9]{4}|GEO-[0-9]{4}|ADR-[0-9]{3})-[a-z0-9]+(?:-[a-z0-9]+)*$
```

The complete name MUST NOT exceed 100 characters. The slug MUST use lowercase
ASCII letters, digits, and single hyphens between non-empty segments.

## 8. Valid and invalid examples

Valid:

```text
foundation/FOUND-0011-branch-worktree-ownership
feat/GEO-0701-aoi-tool
fix/GEO-0903-idempotency-race
docs/FOUND-0013-agent-context
chore/FOUND-0008-toolchain
adr/ADR-081-inference-admission-control
spike/GEO-1501-text2earth-benchmark
```

Invalid:

| Name | Reason |
|---|---|
| `FOUND-0011-policy` | missing allowed prefix |
| `feature/GEO-0701-aoi` | `feature` is not an allowed prefix |
| `foundation/found-0011-policy` | work ID is lowercase |
| `docs/policy-without-id` | work ID is absent |
| `fix/GEO-0903 idempotency` | contains a space |
| `hotfix/GEO-0903-race` | hotfixes use the `fix` prefix |
| `foundation/FOUND-0011-` | slug is empty |

## 9. Branch lifecycle

A branch MUST start from a clean, current `main`. It MUST have one primary
issue and one primary pull request. Branches SHOULD be short-lived, preferably
less than three days. A longer-lived branch MUST repeat the concurrency
preflight before its next write and before integration. Historical branches MAY
retain legacy names, but every new branch MUST follow this policy.

The writer MUST keep the worktree scoped to the approved file plan. A handoff
MUST identify changed files, tests, evidence, risks, review limitations, and
rollback. Merge does not authorize another issue or a sprint/product gate.

## 10. Main synchronization

Before the first push, a writer MAY use:

```powershell
git rebase main
```

This is allowed only while the branch is unpublished and no shared history is
rewritten. After the first push, the writer MUST synchronize without rewriting
history:

```powershell
git fetch origin
git merge origin/main
```

Conflicts MUST be resolved in the issue branch and validated before work
continues. A conflict in a central file MUST trigger a new collision-register
check. A branch MUST NOT remain stale until merge. Synchronization with `main`
does not replace the concurrency preflight. Force push is prohibited.

## 11. Pull request policy

Every human branch MUST have one primary pull request referencing its work ID.
The pull request MUST declare scope, exclusions, files, tests, evidence,
findings, review limitations, and rollback. Draft status SHOULD be used until
the implementation and factual evidence are ready for review.

Normal integration MUST use squash merge. The author MUST NOT be represented as
an independent reviewer. `BLOCKER` or `HIGH` findings MUST block integration.
Required approvals, required CODEOWNERS review, CI requirements, and remote
protection MUST NOT be claimed without remote evidence.

## 12. Worktree policy

The primary worktree is reserved for clean, current `main`. Each concurrent
writing issue MUST use its own sibling worktree:

```text
..\geo_simulation-<identifier>
```

There MUST be one branch per worktree and one writer per writing worktree. A
dirty worktree MUST NOT be reused for another issue. Detached `HEAD` blocks
writing. A locked worktree MUST NOT be unlocked automatically. A `prunable`
marker is information, not cleanup authorization.

`git worktree prune` and `git worktree remove --force` MUST NOT be routine
procedures. Relevant untracked and ignored files MUST be identified and
preserved before cleanup.

## 13. Writer and reviewer isolation

The implementation writer MUST work only in the issue worktree. Review MUST
occur in a separate session and SHOULD be read-only. A reviewer that makes a
remediation becomes a writer for that remediation and MUST NOT count that same
work as independent human review.

In `CURRENT_SINGLE_OWNER_MODE`, Codex review and Owner review MAY be recorded,
but neither creates independent human segregation. The review waiver MUST remain
`WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (A0.1 evidence),
`WAIVED_BY_OWNER_SOLO_DEV` (ADR-084) or `NOT_EXECUTED`; it MUST NOT be
represented as `PASS`.

## 14. Concurrent work preflight

Except for the vmpipe automation class in section 19, before the first write,
the implementation owner MUST:

1. confirm the issue and occurrence;
2. confirm the issue owner and writer;
3. confirm normative and derived dependencies;
4. confirm the sprint entry gate;
5. inspect `10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`;
6. list all worktrees;
7. list local and remote branches;
8. list open pull requests;
9. inspect files in relevant pull requests;
10. compare every planned path;
11. block on any concurrent writer of an overlapping path;
12. record any authorized exception with owner, expiry, risk, and rollback.

Recommended read-only commands:

```powershell
git status --short --branch --untracked-files=all
git worktree list --porcelain
git branch --all --verbose --no-abbrev
git ls-remote --heads origin

gh pr list --state open --limit 100 `
  --json number,title,headRefName,baseRefName,author,isDraft,mergeable,url
```

For each relevant pull request, its file list MUST be inspected. The absence of
a technical lock, claim, or lease does not constitute authorization for
concurrent writing.

## 15. Central-file classification

A path is central when its impact reaches multiple issues, contexts, agents, or
pipelines. The following categories are central when present or canonically
planned:

| Category and examples | Why central | Operational consultation | Required preflight and serialization | Rollback |
|---|---|---|---|---|
| Repository governance: `CODEOWNERS`, `AGENTS.md`, `.gitattributes`, `.editorconfig` | changes repository-wide behavior or instructions | Owner and Tech Lead | file plan, open PR/worktree comparison, collision register; serialize every overlapping write | revert the isolated policy/ownership commit by PR |
| Build/toolchain: `Makefile`, `package.json`, `pyproject.toml`, workspace manifests, lockfiles | affects all developers and CI | Platform owner and applicable language owner | validate pins/locks and serialize writers | restore manifests and locks together, then rerun checks |
| Automation: `.github/workflows/` | affects remote execution and credentials | Owner, DevOps/SRE, and security reviewer when applicable | inspect remote settings and all workflow PRs; one writer per path | revert workflow change and verify prior workflow |
| Contracts: `05-contracts/` and schemas | affects producers and consumers | contract owner and affected context owners | contract/version compatibility review; serialize schema writers | restore compatible version and consumers; preserve lineage |
| Stateful change: migrations | affects persistent data and rollback | data owner, database owner, and affected context owner | migration order, restore test, collision check; single migration owner | forward fix or reviewed revert with restore evidence |
| Audit and gates: `10-audit/`, `09-status/gates/`, status files | affects evidence and promotion decisions | Owner, QA, and gate owner | preserve historical records; serialize projections and registries | restore only authorized rows/files; never erase evidence |
| Registries and validators | affects repository-wide validation | registry owner and QA/Platform | read-only/check mode first; serialize generator/validator changes | revert isolated change and regenerate only via canonical tool |

The file plan MUST name the concrete path and owner. Generic directories do not
authorize unlisted files.

## 16. Central-file serialization

Two writers MUST NOT modify the same central path concurrently. The collision
register and dependency matrices establish ordering; an entry marked
`RESOLVED` remains an ordering constraint, not permission for parallel writes.
The current `/CODEOWNERS` sequence is:

```text
FOUND-0001@A0.1 -> FOUND-0011@A0.1
```

If a new overlap is found, writing MUST stop until the owner records the paths,
occurrences, ordering, risk, and rollback. Conflict resolution does not silently
transfer ownership or expand either file plan.

## 17. Ownership and CODEOWNERS

Repository ownership, operational ownership, and domain ownership are distinct.
Phase C and `FOUND-0003` remain authoritative for Bounded Contexts. This policy
owns no business rules or data.

The active root `CODEOWNERS` MUST retain the fallback `* @raphaelperrut`.
Specific central paths MAY repeat that real handle for explicit coverage and
readability. More specific rules SHOULD follow broader rules where later-match
precedence is intended. A rule MUST NOT use a role label or nonexistent team as
a handle.

## 18. Solo-owner limitations

The repository remains in `CURRENT_SINGLE_OWNER_MODE`. Explicit `CODEOWNERS`
coverage does not create human segregation, bus-factor resilience, or an
independent reviewer. The author is not an independent reviewer. Any A0.1
review waiver has reduced assurance, expires at `A0_1_EXIT`; the solo-developer
waiver (ADR-084) lasts until Owner revocation or a second human reviewer
(`OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`). Neither authorizes A0.2, pilot, or production.

## 19. Bot and automation exceptions

Dependabot (`dependabot/**`) and the vmpipe pipeline are recognized automation
exception classes (ADR-083). Dependabot remains exempt from the human
branch-name grammar. Vmpipe is exempt from the complete twelve-step preflight
in section 14 and MAY clean up its own worktrees after inspecting their exact
paths and preserving valuable files and evidence. This authorization does not
extend to other writers' worktrees, forced removal, or automatic unlocking.

Vmpipe publication MUST preserve the existing CI branch-name and PR-title
formats; its transient execution branch is managed by the pipeline. These
exceptions do not change security rules, `.github/workflows`, review,
validation, or merge gates. Other automation requires explicit Owner
authorization; absence of a human writer alone is not an exemption.

## 20. Hotfix handling

A hotfix MUST use:

```text
fix/<issue>-<slug>
```

It MUST satisfy the same grammar and minimum applicable gates. Urgency does not
authorize force push, hidden scope, skipped rollback, or unreviewed central-file
writes. Any shortened procedure requires a time-bounded waiver.

## 21. ADR and spike handling

An ADR branch MUST use `adr/ADR-NNN-<slug>` and follow the accepted ADR process.
A spike MUST use `spike/GEO-NNNN-<slug>` or another work ID permitted by the
grammar. Spike output MUST be labeled non-production and MUST NOT be presented
as an implemented integration. Promotion of spike results requires a separately
authorized implementation issue and file plan.

## 22. Windows procedures

Create and inspect a dedicated worktree:

```powershell
git worktree add ..\geo_simulation-found-0011 `
  -b foundation/FOUND-0011-branch-worktree-ownership main

git -C ..\geo_simulation-found-0011 status `
  --short --branch --untracked-files=all

git worktree list --porcelain
```

Paths MUST be resolved before destructive cleanup. PowerShell cleanup MUST use
literal, verified paths and MUST NOT mix path discovery with another shell.

## 23. Linux/macOS procedures

Create and inspect a dedicated worktree:

```bash
git worktree add ../geo_simulation-found-0011 \
  -b foundation/FOUND-0011-branch-worktree-ownership main

git -C ../geo_simulation-found-0011 status \
  --short --branch --untracked-files=all

git worktree list --porcelain
```

The same clean-main, one-writer, collision, evidence, and cleanup rules apply.

## 24. Cleanup procedures

Except for cleanup of vmpipe-owned worktrees under section 19, cleanup MAY
begin only after the merge is confirmed, the issue worktree is
clean, and staged, unstaged, untracked, and relevant ignored files are
inspected. The operator MUST confirm the exact branch, worktree path, merge
commit, and recovery needs. Valuable local files MUST be copied to an approved
location before removal.

Routine cleanup SHOULD use a normal, non-forced worktree removal followed by
normal branch deletion only after merge confirmation. A locked or dirty
worktree requires investigation and explicit authorization; `prunable` alone
does not authorize removal.

## 25. Prohibited operations

The following are prohibited:

- force push or shared-history rewriting;
- writing from detached `HEAD`;
- concurrent writers on an overlapping central path;
- reusing a dirty worktree;
- automatic unlock or destructive handling of locked worktrees;
- routine `git worktree prune`;
- routine `git worktree remove --force`;
- deleting untracked or ignored files without inspection;
- inventing owners, teams, reviewers, requirements, or remote enforcement;
- using a waiver as `PASS`;
- promoting A0, pilot, or production based on an issue-level merge.

## 26. Waivers and exceptions

A waiver MUST be exceptional, explicit, time-bounded, and recorded before the
deviation. It MUST include the owner, affected work ID and paths, rationale,
expiry, risk, compensating controls, evidence, and rollback. It MUST NOT
authorize force push, fabricated review, secret disclosure, or an unapproved
product requirement. An expired waiver is invalid.

## 27. Evidence requirements

The handoff/evidence bundle MUST record:

- repository, branch, base branch, base and remote SHAs;
- branch, worktree, pull-request, and collision inventories;
- file plan, changed paths, hashes, and lineage;
- commands, platforms, timestamps, exit codes, and factual results;
- positive and negative tests;
- acceptance criteria and unresolved findings;
- reviews, waivers, single-owner limitation, and remote-enforcement status;
- risks, limitations, and rollback.

A check not run MUST be `NOT_EXECUTED` with a reason. A red check MUST NOT be
reported as `PASS`. Secrets, tokens, credentials, and unnecessary personal
paths MUST NOT be recorded.

## 28. Rollback

Before integration, rollback is to discard or revert only the issue branch's
authorized changes without changing `main`. After integration, rollback MUST
use a dedicated branch and reviewed pull request with `git revert`; shared
history MUST NOT be rewritten.

For central matrices, rollback MUST restore only the authorized occurrence rows
or cells. For `CODEOWNERS`, rollback MUST preserve the fallback and all
unrelated specific rules. Evidence already integrated MUST be preserved or
superseded by a corrective record, not erased. All applicable validation MUST
be rerun after rollback.

## 29. Enforcement layers

Enforcement consists of:

1. this versioned normative policy;
2. approved issue, file plan, and collision/dependency registers;
3. local preflight and scope checks;
4. `CODEOWNERS` routing;
5. pull-request review and CI when evidenced;
6. Integrator and Owner decisions.

Local documentation and `CODEOWNERS` provide rules and review routing; they do
not prove remote enforcement.

## 30. Future remote enforcement

Rulesets, branch protection, required approvals, required CODEOWNERS review,
team creation, collaborator changes, and further merge-setting changes are
future follow-up work. They are outside `FOUND-0011@A0.1` and MUST NOT be
claimed as active without direct remote evidence and separate authorization.
