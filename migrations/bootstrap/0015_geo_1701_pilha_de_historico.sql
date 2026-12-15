-- GEO-1701: layered edit history (EditSession, EditRevision) in tenant_local.
-- Revisions never carry pixels: before_ref/after_ref/mask_ref are storage references only.
-- Tenant isolation follows the existing bootstrap pattern: tenant_id NOT NULL on every row,
-- composite (tenant_id, ...) keys so no reference crosses tenants, and tenant-scoped adapter queries.
-- The runtime role has no DDL and no DELETE. Undo/redo only flip edit_revision.active and move
-- the session pointer; every other edit_revision column is immutable (column-level UPDATE grant).
-- Rollback (manual, only on an empty local scaffold, after reverting the adapter):
--   ALTER TABLE tenant_local.edit_session DROP CONSTRAINT edit_session_active_revision_fk;
--   DROP TABLE tenant_local.edit_revision;
--   DROP TABLE tenant_local.edit_session;
--   DELETE FROM platform.schema_migrations WHERE version = '0015';
-- Preserve the history rows and the ledger in databases with data.
CREATE TABLE tenant_local.edit_session (
    session_id uuid PRIMARY KEY,
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    -- expected_version / ETag: incremented by every committed mutation.
    version integer NOT NULL DEFAULT 1 CHECK (version >= 1),
    active_revision_id uuid,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, session_id)
);

CREATE TABLE tenant_local.edit_revision (
    revision_id uuid PRIMARY KEY,
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    session_id uuid NOT NULL,
    parent_revision_id uuid,
    layer_order integer NOT NULL CHECK (layer_order >= 0),
    active boolean NOT NULL DEFAULT true,
    model_id text NOT NULL CHECK (btrim(model_id) <> ''),
    params jsonb NOT NULL CHECK (
        jsonb_typeof(params) = 'object' AND octet_length(params::text) <= 16384
    ),
    before_ref text NOT NULL CHECK (btrim(before_ref) <> '' AND length(before_ref) <= 2048),
    after_ref text NOT NULL CHECK (btrim(after_ref) <> '' AND length(after_ref) <= 2048),
    mask_ref text CHECK (mask_ref IS NULL OR (btrim(mask_ref) <> '' AND length(mask_ref) <= 2048)),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, session_id, revision_id),
    FOREIGN KEY (tenant_id, session_id)
        REFERENCES tenant_local.edit_session (tenant_id, session_id),
    FOREIGN KEY (tenant_id, session_id, parent_revision_id)
        REFERENCES tenant_local.edit_revision (tenant_id, session_id, revision_id),
    CHECK (parent_revision_id IS NULL OR parent_revision_id <> revision_id)
);

ALTER TABLE tenant_local.edit_session ADD CONSTRAINT edit_session_active_revision_fk
    FOREIGN KEY (tenant_id, session_id, active_revision_id)
    REFERENCES tenant_local.edit_revision (tenant_id, session_id, revision_id);

-- At most one active revision per layer of a session.
CREATE UNIQUE INDEX edit_revision_one_active_per_layer_idx
    ON tenant_local.edit_revision (tenant_id, session_id, layer_order) WHERE active;
CREATE INDEX edit_revision_session_order_idx
    ON tenant_local.edit_revision (tenant_id, session_id, layer_order, created_at);

ALTER TABLE tenant_local.edit_session OWNER TO migration_role;
ALTER TABLE tenant_local.edit_revision OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.edit_session, tenant_local.edit_revision
    FROM PUBLIC, runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.edit_session, tenant_local.edit_revision
    TO runtime_role;
GRANT UPDATE (version, active_revision_id, updated_at) ON TABLE tenant_local.edit_session
    TO runtime_role;
GRANT UPDATE (active) ON TABLE tenant_local.edit_revision TO runtime_role;
