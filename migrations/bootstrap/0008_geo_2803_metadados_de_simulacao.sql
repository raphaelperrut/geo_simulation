-- GEO-2803: append-only metadata of a labelled synthetic simulation output.
-- Rollback (manual, only on an empty local scaffold):
--   DROP TABLE tenant_local.simulation_metadata;
--   DELETE FROM platform.schema_migrations WHERE version = '0008';
CREATE TABLE tenant_local.simulation_metadata (
    simulation_id uuid PRIMARY KEY CHECK (simulation_id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    project_id text NOT NULL CHECK (btrim(project_id) <> ''),
    source_id text CHECK (source_id IS NULL OR btrim(source_id) <> ''),
    created_by text NOT NULL CHECK (btrim(created_by) <> ''),
    created_at timestamptz NOT NULL,
    label text NOT NULL CHECK (label = 'SYNTHETIC'),
    output_sha256 text CHECK (output_sha256 IS NULL OR output_sha256 ~ '^[0-9a-fA-F]{64}$'),
    output_media_type text CHECK (output_media_type IS NULL OR btrim(output_media_type) <> ''),
    prompt_text text NOT NULL CHECK (
        btrim(prompt_text) <> '' AND char_length(prompt_text) BETWEEN 1 AND 4000
    ),
    prompt_sha256 text NOT NULL CHECK (prompt_sha256 ~ '^[0-9a-fA-F]{64}$'),
    engine_name text CHECK (engine_name IS NULL OR btrim(engine_name) <> ''),
    engine_version text CHECK (engine_version IS NULL OR btrim(engine_version) <> ''),
    seed bigint NOT NULL,
    parameters jsonb NOT NULL CHECK (
        jsonb_typeof(parameters) = 'object' AND octet_length(parameters::text) <= 16384
    ),
    correlation_id text CHECK (correlation_id IS NULL OR btrim(correlation_id) <> '')
);

CREATE INDEX simulation_metadata_tenant_project_created_idx
    ON tenant_local.simulation_metadata (tenant_id, project_id, created_at);

ALTER TABLE tenant_local.simulation_metadata OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.simulation_metadata FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.simulation_metadata FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.simulation_metadata TO runtime_role;
