-- GEO-0901: authoritative job state in PostgreSQL (ADR-002); Redis/Celery only transport.
-- Rollback (manual, only on an empty local scaffold):
--   DROP TABLE tenant_local.processing_job;
--   DELETE FROM platform.schema_migrations WHERE version = '0009';
CREATE TABLE tenant_local.processing_job (
    job_id uuid PRIMARY KEY CHECK (job_id::text ~ '^.{14}7.{4}[89ab]'),
    operation_id uuid NOT NULL CHECK (operation_id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id uuid NOT NULL,
    organization_id uuid NOT NULL,
    project_id uuid,
    job_type text NOT NULL CHECK (btrim(job_type) <> ''),
    queue text NOT NULL CHECK (queue IN ('cpu', 'gpu', 'export', 'analysis', 'maintenance')),
    state text NOT NULL CHECK (
        state IN (
            'PENDING', 'QUEUED', 'RUNNING', 'SUCCEEDED', 'FAILED',
            'CANCEL_REQUESTED', 'CANCELLED', 'TIMED_OUT', 'BLOCKED'
        )
    ),
    progress_phase text CHECK (
        progress_phase IS NULL
        OR progress_phase IN ('PREPARING', 'EXECUTING', 'COMPOSITING', 'PUBLISHING', 'CANCELLING')
    ),
    completion_disposition text CHECK (
        completion_disposition IS NULL
        OR completion_disposition IN ('NORMAL', 'COMPLETED_AFTER_CANCEL_REQUEST')
    ),
    idempotency_key text NOT NULL CHECK (btrim(idempotency_key) <> ''),
    operation_fingerprint text NOT NULL CHECK (btrim(operation_fingerprint) <> ''),
    input_hash text NOT NULL CHECK (input_hash ~ '^[0-9a-f]{64}$'),
    version integer NOT NULL CHECK (version >= 1),
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts integer NOT NULL CHECK (max_attempts >= 1),
    timeout_seconds integer NOT NULL CHECK (timeout_seconds >= 1),
    worker_id text CHECK (worker_id IS NULL OR btrim(worker_id) <> ''),
    lease_expires_at timestamptz,
    error_code text CHECK (error_code IS NULL OR btrim(error_code) <> ''),
    created_at timestamptz NOT NULL,
    updated_at timestamptz NOT NULL,
    CHECK ((worker_id IS NULL) = (lease_expires_at IS NULL)),
    CHECK (attempts <= max_attempts),
    UNIQUE (tenant_id, idempotency_key)
);

CREATE INDEX processing_job_tenant_project_idx
    ON tenant_local.processing_job (tenant_id, project_id);
CREATE INDEX processing_job_tenant_state_idx
    ON tenant_local.processing_job (tenant_id, state);
CREATE INDEX processing_job_lease_idx
    ON tenant_local.processing_job (lease_expires_at) WHERE lease_expires_at IS NOT NULL;

ALTER TABLE tenant_local.processing_job OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.processing_job FROM PUBLIC, runtime_role;
REVOKE DELETE ON TABLE tenant_local.processing_job FROM runtime_role;
GRANT SELECT, INSERT, UPDATE ON TABLE tenant_local.processing_job TO runtime_role;
