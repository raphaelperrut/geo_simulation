-- GEO-1004: append-only audit of every EditRouter decision (ROUTED) and refusal (REFUSED).
-- Never stores prompts, pixels, manifests or credentials: only ids, revisions, hashes and codes.
-- Rollback (manual, only on an empty local scaffold):
--   DROP TABLE tenant_local.router_audit;
--   DELETE FROM platform.schema_migrations WHERE version = '0014';
-- Preserve the audit rows and the ledger in databases with data.
CREATE TABLE tenant_local.router_audit (
    id uuid PRIMARY KEY CHECK (id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    project_id text NOT NULL CHECK (btrim(project_id) <> ''),
    correlation_id text NOT NULL CHECK (btrim(correlation_id) <> ''),
    operation text NOT NULL CHECK (operation IN ('image.edit.v1')),
    schema_version text NOT NULL CHECK (btrim(schema_version) <> ''),
    -- decision_hash of a RoutedEdit, or refusal_hash of a RoutingRefusal (full canonical body).
    decision_hash text NOT NULL CHECK (decision_hash ~ '^[0-9a-f]{64}$'),
    outcome text NOT NULL CHECK (outcome IN ('ROUTED', 'REFUSED')),
    selected_candidate text CHECK (selected_candidate IS NULL OR btrim(selected_candidate) <> ''),
    effective_backend_id text CHECK (
        effective_backend_id IS NULL OR btrim(effective_backend_id) <> ''
    ),
    effective_model_manifest_id text CHECK (
        effective_model_manifest_id IS NULL OR btrim(effective_model_manifest_id) <> ''
    ),
    -- ModelRegistration.revision of the effective model manifest; NULL when REFUSED.
    model_version text CHECK (model_version IS NULL OR btrim(model_version) <> ''),
    candidate_order text[] NOT NULL,
    rejected_candidates jsonb NOT NULL CHECK (
        jsonb_typeof(rejected_candidates) = 'array'
        AND octet_length(rejected_candidates::text) <= 16384
    ),
    allow_fallback boolean,
    maximum_fallbacks smallint CHECK (maximum_fallbacks IS NULL OR maximum_fallbacks BETWEEN 0 AND 3),
    fallback_history text[] NOT NULL,
    fallback_reason_codes text[] NOT NULL,
    refusal_reason_codes text[] NOT NULL,
    parameters jsonb NOT NULL CHECK (
        jsonb_typeof(parameters) = 'object' AND octet_length(parameters::text) <= 16384
    ),
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (
        (
            outcome = 'ROUTED'
            AND selected_candidate IS NOT NULL
            AND effective_backend_id IS NOT NULL
            AND effective_model_manifest_id IS NOT NULL
            AND model_version IS NOT NULL
            AND allow_fallback IS NOT NULL
            AND maximum_fallbacks IS NOT NULL
            AND selected_candidate = ANY (candidate_order)
            AND cardinality(refusal_reason_codes) = 0
        )
        OR (
            outcome = 'REFUSED'
            AND selected_candidate IS NULL
            AND effective_backend_id IS NULL
            AND effective_model_manifest_id IS NULL
            AND model_version IS NULL
            AND allow_fallback IS NULL
            AND maximum_fallbacks IS NULL
            AND cardinality(candidate_order) = 0
            AND cardinality(refusal_reason_codes) > 0
        )
    )
);

CREATE INDEX router_audit_tenant_project_created_idx
    ON tenant_local.router_audit (tenant_id, project_id, created_at);

ALTER TABLE tenant_local.router_audit OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.router_audit FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.router_audit FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.router_audit TO runtime_role;
