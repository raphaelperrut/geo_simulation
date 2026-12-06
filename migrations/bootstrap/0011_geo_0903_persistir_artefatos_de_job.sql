-- GEO-0903: append-only registry of the artifacts a job produced or consumed.
-- job_id is an opaque identifier owned by Processing (no foreign key: Storage never imports it).
-- Rollback (manual, only on an empty local scaffold, after reverting the writer):
--   DROP TABLE tenant_local.job_artifact;
--   DELETE FROM platform.schema_migrations WHERE version = '0011';
CREATE TABLE tenant_local.job_artifact (
    artifact_id uuid PRIMARY KEY CHECK (artifact_id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id uuid NOT NULL,
    project_id uuid NOT NULL,
    job_id uuid NOT NULL,
    role text NOT NULL CHECK (
        role IN ('patch', 'mask', 'scribble', 'prompt', 'output', 'overlay', 'log')
    ),
    artifact_type text NOT NULL CHECK (
        artifact_type IN ('GEOTIFF', 'MASK', 'PROMPT_BUNDLE', 'COG', 'LOG')
    ),
    storage_uri text NOT NULL,
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    size_bytes bigint NOT NULL CHECK (size_bytes >= 0),
    media_type text NOT NULL,
    classification text NOT NULL,
    created_at timestamptz NOT NULL
);

CREATE INDEX job_artifact_tenant_job_idx ON tenant_local.job_artifact (tenant_id, job_id);
CREATE INDEX job_artifact_tenant_project_idx ON tenant_local.job_artifact (tenant_id, project_id);

ALTER TABLE tenant_local.job_artifact OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.job_artifact FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.job_artifact FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.job_artifact TO runtime_role;
