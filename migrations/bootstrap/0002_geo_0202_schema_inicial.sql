-- Applied and recorded atomically by the GEO-0202 bootstrap (GEO-0202@1.2).
-- Initial business schema, owned by migration_role inside the tenant schema.
-- Tables are created by the bootstrap administrator and then handed over to
-- migration_role; runtime_role only receives DML grants, never DDL.

CREATE TABLE tenant_local.project (
    project_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL CHECK (btrim(name) <> ''),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE tenant_local.asset (
    asset_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id uuid NOT NULL REFERENCES tenant_local.project (project_id),
    name text NOT NULL CHECK (btrim(name) <> ''),
    footprint postgis.geometry(Polygon, 4326),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX asset_project_id_idx ON tenant_local.asset (project_id);
CREATE INDEX asset_footprint_gist_idx ON tenant_local.asset USING gist (footprint);

CREATE TABLE tenant_local.run_registry (
    run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id uuid NOT NULL REFERENCES tenant_local.project (project_id),
    status text NOT NULL DEFAULT 'QUEUED'
        CHECK (status IN ('QUEUED', 'RUNNING', 'SUCCEEDED', 'FAILED')),
    lineage text NOT NULL CHECK (btrim(lineage) <> ''),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX run_registry_project_id_idx ON tenant_local.run_registry (project_id);

ALTER TABLE tenant_local.project OWNER TO migration_role;
ALTER TABLE tenant_local.asset OWNER TO migration_role;
ALTER TABLE tenant_local.run_registry OWNER TO migration_role;

REVOKE ALL ON TABLE tenant_local.project, tenant_local.asset, tenant_local.run_registry
    FROM PUBLIC;
GRANT SELECT, INSERT, UPDATE ON TABLE
    tenant_local.project, tenant_local.asset, tenant_local.run_registry TO runtime_role;

-- Runtime must not reach server files, programs or large-object file I/O.
DO $$
DECLARE
    signature text;
    target regprocedure;
BEGIN
    FOREACH signature IN ARRAY ARRAY[
        'pg_catalog.pg_read_file(text)',
        'pg_catalog.pg_read_file(text, bigint, bigint)',
        'pg_catalog.pg_read_file(text, bigint, bigint, boolean)',
        'pg_catalog.pg_read_binary_file(text)',
        'pg_catalog.pg_read_binary_file(text, bigint, bigint)',
        'pg_catalog.pg_read_binary_file(text, bigint, bigint, boolean)',
        'pg_catalog.pg_ls_dir(text)',
        'pg_catalog.lo_import(text)',
        'pg_catalog.lo_import(text, oid)',
        'pg_catalog.lo_export(oid, text)'
    ]
    LOOP
        target := to_regprocedure(signature);
        IF target IS NOT NULL THEN
            EXECUTE format(
                'REVOKE EXECUTE ON FUNCTION %s FROM PUBLIC, runtime_role, app_role', target
            );
        END IF;
    END LOOP;
END
$$;
