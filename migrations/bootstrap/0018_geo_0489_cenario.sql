-- GEO-0489. Preserve snapshots and the ledger on rollback in populated databases.
CREATE TABLE tenant_local.scenario_snapshot (
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    organization_id text NOT NULL CHECK (btrim(organization_id) <> ''),
    project_id uuid NOT NULL REFERENCES tenant_local.project (project_id),
    version bigint NOT NULL CHECK (version > 0),
    payload jsonb NOT NULL CHECK (
        jsonb_typeof(payload) = 'object' AND octet_length(payload::text) <= 16384
    ),
    hash text NOT NULL CHECK (hash ~ '^[0-9a-f]{64}$'),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (tenant_id, organization_id, project_id, version)
);
ALTER TABLE tenant_local.scenario_snapshot OWNER TO migration_role;
REVOKE ALL ON tenant_local.scenario_snapshot FROM PUBLIC, runtime_role;
GRANT SELECT, INSERT ON tenant_local.scenario_snapshot TO runtime_role;
