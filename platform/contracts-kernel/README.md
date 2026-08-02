# Contracts kernel

`platform/contracts-kernel` is a transversal architectural capability owned by
`PLATFORM`; it is not a Bounded Context. Its public surface is limited to
stable cross-context conventions, opaque identifiers, time/error primitives,
and shared envelopes such as the event envelope. Contract-specific language,
payloads, schemas, and lifecycle rules remain semantically owned by their
producer under `contexts/<context>/contracts-public/`.

## Governance registry

[`contracts-manifest.json`](contracts-manifest.json) is the deterministic
governance registry for the public artifacts currently synchronized by
`10-audit/sync_contract_registry.py`. It records these closed fields per entry:

- `id`: stable unique artifact identifier;
- `category`: `document`, `schema`, `example`, `reference`, or `conformance`;
- `owner`: `PLATFORM` or one of the ten canonical producer contexts;
- `source`: repository-relative producer-owned path;
- `projection`: repository-relative path in `05-contracts/`;
- `version`, `format`, and `status`: governed artifact metadata;
- `consumers`: the authorized consumer scope (`PUBLIC_CONTRACT_CONSUMERS`);
- `artifact_mode`: `MANUAL_SOURCE_DERIVED_PROJECTION`;
- `integrity`: the byte-for-byte synchronization mechanism.

The manifest is a registry of ownership, discovery, versions, and projections;
it is not a universal semantic source. The producer-owned artifact remains the
semantic source. `05-contracts/` is a derived compatibility/release projection,
and generated code is never a source of truth. The registry validates structure,
owners, unique IDs and paths, source/projection direction, repository coverage,
deterministic ordering, and byte drift. `--check` is strictly read-only; update
mode atomically replaces only projections already listed in the manifest and
never rewrites the manifest or a producer-owned source.

## Boundary rules

- The kernel must not import `contexts/`, application, adapters, or
  infrastructure.
- Consumers import only published contract surfaces; they do not import another
  context's internals.
- Domain types, entities, ORM models, commands, queries, repositories, business
  policies, and generic helpers are prohibited here.
- Producer-owned contracts stay in their context; transversal conventions and
  envelopes stay in this kernel.
- This occurrence does not create a publishable npm or Python package, OpenAPI
  document, endpoint, SDK, client, generator, or compatibility checker.
- Future incompatible changes require governed SemVer, consumer migration,
  rollback, and any applicable successor ADR while preserving ownership.

The normative authorities are ADR-037, ADR-041,
`03-architecture/MONOREPO_LAYOUT.md`, the DDD ownership sources under
`03-architecture/ddd/`, and `05-contracts/README.md`. Updating the manifest,
derived projections, Phase F matrices, validation projections, and factual
evidence is one atomic completion unit; partial reconciliation fails closed.
