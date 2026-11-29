-- Applied and recorded atomically by the GEO-0202 bootstrap (GEO-0203@1.2).
-- Repository tables, owned by migration_role inside the tenant schema (same pattern as 0002).
-- asset and run_registry are NOT recreated: they are only extended with idempotent ADD COLUMN.
-- runtime_role only receives DML grants (never DDL or DELETE); append-only tables get no UPDATE.

ALTER TABLE tenant_local.project
    ADD COLUMN IF NOT EXISTS tenant_id text,
    ADD COLUMN IF NOT EXISTS organization_id text;

ALTER TABLE tenant_local.asset
    ADD COLUMN IF NOT EXISTS asset_type text NOT NULL DEFAULT 'RASTER'
        CHECK (asset_type IN ('RASTER')),
    ADD COLUMN IF NOT EXISTS epsg integer,
    ADD COLUMN IF NOT EXISTS nodata double precision,
    ADD COLUMN IF NOT EXISTS content_sha256 text
        CHECK (content_sha256 IS NULL OR content_sha256 ~ '^[0-9a-f]{64}$');

ALTER TABLE tenant_local.run_registry
    ADD COLUMN IF NOT EXISTS run_type text NOT NULL DEFAULT 'WORKFLOW_JOB'
        CHECK (run_type IN ('WORKFLOW_JOB'));

CREATE TABLE IF NOT EXISTS tenant_local.scene (
    scene_id uuid PRIMARY KEY,
    project_id uuid NOT NULL REFERENCES tenant_local.project (project_id),
    name text NOT NULL CHECK (btrim(name) <> ''),
    active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS scene_project_id_idx ON tenant_local.scene (project_id);

CREATE TABLE IF NOT EXISTS tenant_local.layer (
    layer_id uuid PRIMARY KEY,
    scene_id uuid NOT NULL REFERENCES tenant_local.scene (scene_id),
    project_id uuid NOT NULL REFERENCES tenant_local.project (project_id),
    kind text NOT NULL CHECK (kind IN ('BASE', 'OVERLAY')),
    asset_id text NOT NULL CHECK (btrim(asset_id) <> ''),
    z_index integer NOT NULL,
    opacity double precision NOT NULL CHECK (opacity >= 0 AND opacity <= 1),
    active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS layer_scene_id_idx ON tenant_local.layer (scene_id);
CREATE UNIQUE INDEX IF NOT EXISTS layer_one_active_base_idx
    ON tenant_local.layer (scene_id) WHERE kind = 'BASE' AND active;

CREATE TABLE IF NOT EXISTS tenant_local.data_source (
    data_source_id uuid PRIMARY KEY,
    tenant_id text NOT NULL,
    organization_id text NOT NULL,
    source_id text NOT NULL CHECK (btrim(source_id) <> ''),
    owner_principal_id text NOT NULL,
    kind text NOT NULL,
    location text NOT NULL,
    provider_policy_id text NOT NULL,
    provider_id text NOT NULL,
    license_text_hash text,
    geo_spec jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (tenant_id, source_id)
);

CREATE TABLE IF NOT EXISTS tenant_local.license_attestation (
    attestation_id uuid PRIMARY KEY,
    provider_policy_id text NOT NULL,
    provider_id text NOT NULL,
    policy_version text NOT NULL,
    attested_by text NOT NULL,
    attested_at timestamptz NOT NULL,
    tenant_id text NOT NULL,
    project_id text NOT NULL,
    source_id text NOT NULL,
    text_hash text NOT NULL CHECK (text_hash ~ '^[0-9a-f]{64}$'),
    valid_until timestamptz
);
CREATE INDEX IF NOT EXISTS license_attestation_source_idx
    ON tenant_local.license_attestation (tenant_id, source_id);

CREATE TABLE IF NOT EXISTS tenant_local.edit_job (
    edit_job_id uuid PRIMARY KEY,
    edit_session_id text NOT NULL CHECK (btrim(edit_session_id) <> ''),
    tenant_id uuid NOT NULL,
    organization_id uuid NOT NULL,
    project_id uuid NOT NULL, -- opaque id: no cross-context foreign key
    operation_kind text NOT NULL
        CHECK (operation_kind IN ('ADD', 'REMOVE', 'REPLACE', 'RESHAPE', 'REFINE')),
    status text NOT NULL
        CHECK (status IN ('DRAFT', 'READY', 'APPLIED', 'REVERTED', 'REJECTED')),
    version integer NOT NULL CHECK (version >= 1),
    updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS edit_job_project_id_idx ON tenant_local.edit_job (project_id);

CREATE TABLE IF NOT EXISTS tenant_local.editing_outbox (
    event_id uuid PRIMARY KEY,
    edit_job_id uuid NOT NULL REFERENCES tenant_local.edit_job (edit_job_id),
    event_type text NOT NULL,
    payload text NOT NULL,
    input_hash text NOT NULL CHECK (input_hash ~ '^[0-9a-f]{64}$'),
    processed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (edit_job_id, input_hash)
);

CREATE TABLE IF NOT EXISTS tenant_local.audit_record (
    seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    audit_id uuid NOT NULL UNIQUE,
    actor_id text NOT NULL CHECK (btrim(actor_id) <> ''),
    action text NOT NULL CHECK (btrim(action) <> ''),
    resource_type text NOT NULL,
    resource_id text NOT NULL,
    correlation_id text NOT NULL,
    occurred_at timestamptz NOT NULL,
    payload text NOT NULL,
    prev_hash text NOT NULL CHECK (prev_hash ~ '^[0-9a-f]{64}$'),
    record_hash text NOT NULL CHECK (record_hash ~ '^[0-9a-f]{64}$'),
    UNIQUE (prev_hash)
);

ALTER TABLE tenant_local.scene OWNER TO migration_role;
ALTER TABLE tenant_local.layer OWNER TO migration_role;
ALTER TABLE tenant_local.data_source OWNER TO migration_role;
ALTER TABLE tenant_local.license_attestation OWNER TO migration_role;
ALTER TABLE tenant_local.edit_job OWNER TO migration_role;
ALTER TABLE tenant_local.editing_outbox OWNER TO migration_role;
ALTER TABLE tenant_local.audit_record OWNER TO migration_role;

REVOKE ALL ON TABLE
    tenant_local.scene, tenant_local.layer, tenant_local.data_source,
    tenant_local.license_attestation, tenant_local.edit_job, tenant_local.editing_outbox,
    tenant_local.audit_record
    FROM PUBLIC;
GRANT SELECT, INSERT, UPDATE ON TABLE
    tenant_local.scene, tenant_local.layer, tenant_local.data_source,
    tenant_local.edit_job, tenant_local.editing_outbox TO runtime_role;
-- Immutable evidence: append-only, no UPDATE for runtime_role.
GRANT SELECT, INSERT ON TABLE
    tenant_local.license_attestation, tenant_local.audit_record TO runtime_role;
