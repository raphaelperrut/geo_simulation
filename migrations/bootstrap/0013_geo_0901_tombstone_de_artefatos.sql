-- GEO-0901: append-only tombstones for ephemeral preview artifacts.
-- Rollback (manual, only on an empty local scaffold, after reverting the writer):
--   DROP TABLE tenant_local.job_artifact_tombstone;
--   DELETE FROM platform.schema_migrations WHERE version = '0013';
-- Preserve tombstones and the ledger in databases with data.
CREATE TABLE tenant_local.job_artifact_tombstone (
    artifact_id uuid NOT NULL CHECK (artifact_id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id uuid NOT NULL,
    project_id uuid NOT NULL,
    job_id uuid NOT NULL,
    role text NOT NULL CHECK (role IN ('patch', 'mask', 'output', 'overlay')),
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    metadata_hash text NOT NULL CHECK (metadata_hash ~ '^[0-9a-f]{64}$'),
    retention_class text NOT NULL CHECK (retention_class = 'ephemeral'),
    state text NOT NULL CHECK (state IN ('PENDING', 'DELETED')),
    reason text NOT NULL CHECK (char_length(reason) BETWEEN 3 AND 500 AND btrim(reason) <> ''),
    audit_reference text NOT NULL CHECK (audit_reference ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{7,159}$'),
    provenance_actor text NOT NULL CHECK (provenance_actor IN ('maintenance_sweep', 'owner')),
    created_at timestamptz NOT NULL,
    deleted_at timestamptz,
    recorded_at timestamptz NOT NULL,
    UNIQUE (artifact_id, state),
    CHECK (
        (state = 'PENDING' AND deleted_at IS NULL)
        OR (state = 'DELETED' AND deleted_at IS NOT NULL AND deleted_at >= created_at)
    )
);

CREATE INDEX job_artifact_tombstone_tenant_project_idx
    ON tenant_local.job_artifact_tombstone (tenant_id, project_id);
CREATE INDEX job_artifact_tombstone_tenant_artifact_idx
    ON tenant_local.job_artifact_tombstone (tenant_id, artifact_id);

ALTER TABLE tenant_local.job_artifact_tombstone OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.job_artifact_tombstone FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.job_artifact_tombstone FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.job_artifact_tombstone TO runtime_role;
