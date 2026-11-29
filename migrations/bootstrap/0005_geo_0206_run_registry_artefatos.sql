-- Processing owns these append-only run references, not the Storage artifacts they describe.
CREATE TABLE tenant_local.run_artifact (
    seq bigserial PRIMARY KEY,
    artifact_id uuid NOT NULL,
    run_id uuid NOT NULL REFERENCES tenant_local.run_registry (run_id),
    logical_key text NOT NULL,
    artifact_type text NOT NULL CHECK (artifact_type IN (
        'RUN_METADATA', 'MODEL_METADATA', 'LOG', 'REFERENCE'
    )),
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    size_bytes bigint NOT NULL CHECK (size_bytes >= 0),
    media_type text NOT NULL CHECK (btrim(media_type) <> ''),
    content jsonb,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (run_id, seq),
    CHECK (
        (artifact_type IN ('RUN_METADATA', 'MODEL_METADATA')
            AND content IS NOT NULL AND jsonb_typeof(content) = 'object'
            AND media_type = 'application/json')
        OR (artifact_type IN ('LOG', 'REFERENCE') AND content IS NULL)
    )
);
CREATE INDEX run_artifact_run_id_idx ON tenant_local.run_artifact (run_id);
CREATE INDEX run_artifact_logical_key_idx ON tenant_local.run_artifact (logical_key);
CREATE INDEX run_artifact_version_idx
    ON tenant_local.run_artifact (run_id, artifact_id, seq DESC);

ALTER TABLE tenant_local.run_artifact OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.run_artifact FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.run_artifact FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.run_artifact TO runtime_role;
REVOKE ALL ON SEQUENCE tenant_local.run_artifact_seq_seq FROM PUBLIC, runtime_role;
GRANT USAGE ON SEQUENCE tenant_local.run_artifact_seq_seq TO runtime_role;
