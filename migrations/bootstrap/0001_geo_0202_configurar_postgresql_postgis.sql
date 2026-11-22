-- Applied and recorded atomically by the GEO-0202 bootstrap.
CREATE ROLE migration_role NOLOGIN;
CREATE ROLE runtime_role NOLOGIN;
CREATE ROLE app_role LOGIN INHERIT;
GRANT runtime_role TO app_role WITH ADMIN FALSE, INHERIT TRUE, SET FALSE;

DO $$
BEGIN
    EXECUTE format('REVOKE ALL ON DATABASE %I FROM PUBLIC', current_database());
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO runtime_role', current_database());
END
$$;
REVOKE ALL ON SCHEMA public FROM PUBLIC;

CREATE SCHEMA platform AUTHORIZATION migration_role;
CREATE SCHEMA tenant_local AUTHORIZATION migration_role;
CREATE SCHEMA postgis AUTHORIZATION migration_role;
CREATE EXTENSION postgis WITH SCHEMA postgis;

REVOKE ALL ON SCHEMA platform, tenant_local, postgis FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA postgis FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA postgis FROM PUBLIC;
REVOKE USAGE ON TYPE postgis.geometry, postgis.geography, postgis.box2d, postgis.box3d
    FROM PUBLIC;
GRANT USAGE ON SCHEMA tenant_local, postgis TO runtime_role;
GRANT USAGE ON TYPE postgis.geometry, postgis.geography, postgis.box2d, postgis.box3d
    TO runtime_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA postgis TO runtime_role;
GRANT SELECT ON postgis.spatial_ref_sys TO runtime_role;

SET LOCAL ROLE migration_role;
CREATE TABLE platform.schema_migrations (
    version text PRIMARY KEY CHECK (version ~ '^[0-9]{4}$'),
    content_sha256 text NOT NULL CHECK (content_sha256 ~ '^[0-9a-f]{64}$'),
    lineage text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
REVOKE ALL ON TABLE platform.schema_migrations FROM PUBLIC;
RESET ROLE;
