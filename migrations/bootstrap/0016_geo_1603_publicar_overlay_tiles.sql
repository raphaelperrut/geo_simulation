-- Processing owns the publication, its recoverable cache journal and event outbox.
-- The COG artifact ID is an opaque Storage reference.
CREATE TABLE tenant_local.overlay_publication (
    tileset_id uuid PRIMARY KEY,
    tenant_id uuid NOT NULL,
    organization_id text NOT NULL,
    project_id uuid NOT NULL,
    actor_id text NOT NULL,
    asset_id uuid NOT NULL,
    tileset_key text NOT NULL CHECK (tileset_key = 'xyz-rgba-v1'),
    cog_sha256 text NOT NULL CHECK (cog_sha256 ~ '^[0-9a-f]{64}$'),
    run_id uuid NOT NULL REFERENCES tenant_local.run_registry (run_id),
    correlation_id uuid NOT NULL,
    state text NOT NULL CHECK (state IN ('CREATED', 'PUBLISHING', 'PUBLISHED', 'FAILED')),
    version integer NOT NULL DEFAULT 0 CHECK (version BETWEEN 0 AND 2),
    started_at timestamptz NOT NULL DEFAULT now(),
    manifest jsonb,
    pending_uris text[] NOT NULL DEFAULT '{}',
    CHECK ((state = 'PUBLISHED') = (manifest IS NOT NULL))
);
CREATE UNIQUE INDEX overlay_publication_tileset_key_idx
    ON tenant_local.overlay_publication (asset_id, tileset_key) WHERE state <> 'FAILED';
CREATE INDEX overlay_publication_tenant_started_idx
    ON tenant_local.overlay_publication (tenant_id, started_at);
CREATE INDEX overlay_publication_tenant_state_idx
    ON tenant_local.overlay_publication (tenant_id, state);

CREATE TABLE tenant_local.overlay_publication_outbox (
    event_id uuid PRIMARY KEY,
    tileset_id uuid NOT NULL UNIQUE REFERENCES tenant_local.overlay_publication (tileset_id),
    envelope jsonb NOT NULL
);

ALTER TABLE tenant_local.overlay_publication OWNER TO migration_role;
ALTER TABLE tenant_local.overlay_publication_outbox OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.overlay_publication, tenant_local.overlay_publication_outbox
    FROM PUBLIC, runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.overlay_publication,
    tenant_local.overlay_publication_outbox TO runtime_role;
GRANT UPDATE (state, version, manifest, pending_uris) ON TABLE tenant_local.overlay_publication
    TO runtime_role;
