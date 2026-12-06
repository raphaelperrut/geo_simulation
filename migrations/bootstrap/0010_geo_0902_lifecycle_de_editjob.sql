-- GEO-0902: append-only history for committed processing_job transitions.
-- Rollback (manual, only on an empty local scaffold, after reverting the writer):
--   DROP TABLE tenant_local.processing_job_transition;
--   ALTER TABLE tenant_local.processing_job DROP CONSTRAINT processing_job_tenant_job_key;
--   DELETE FROM platform.schema_migrations WHERE version = '0010';
ALTER TABLE tenant_local.processing_job ADD CONSTRAINT processing_job_tenant_job_key
    UNIQUE (tenant_id, job_id);

CREATE TABLE tenant_local.processing_job_transition (
    transition_id uuid PRIMARY KEY,
    job_id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    from_state text NOT NULL,
    to_state text NOT NULL,
    progress_phase text,
    reason text NOT NULL CHECK (btrim(reason) <> ''),
    version integer NOT NULL CHECK (version > 1),
    at timestamptz NOT NULL,
    FOREIGN KEY (tenant_id, job_id) REFERENCES tenant_local.processing_job (tenant_id, job_id),
    UNIQUE (tenant_id, job_id, version)
);

CREATE INDEX processing_job_transition_tenant_job_at_idx
    ON tenant_local.processing_job_transition (tenant_id, job_id, at);

ALTER TABLE tenant_local.processing_job_transition OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.processing_job_transition FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.processing_job_transition FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.processing_job_transition TO runtime_role;
