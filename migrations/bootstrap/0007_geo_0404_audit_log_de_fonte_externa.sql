-- GEO-0404: append-only audit of external source use.
-- Rollback (manual, only on an empty local scaffold):
--   DROP TABLE tenant_local.source_usage_audit;
--   DELETE FROM platform.schema_migrations WHERE version = '0007';
CREATE TABLE tenant_local.source_usage_audit (
    audit_id uuid PRIMARY KEY CHECK (audit_id::text ~ '^.{14}7.{4}[89ab]'),
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    project_id text NOT NULL,
    source_id text NOT NULL,
    actor_id text NOT NULL CHECK (btrim(actor_id) <> ''),
    provider_policy_id text NOT NULL,
    policy_version text NOT NULL,
    event_kind text NOT NULL CHECK (event_kind IN ('ATTEMPT', 'ATTESTATION')),
    operation text NOT NULL CHECK (operation IN (
        'can_view', 'can_cache_temporarily', 'can_persist_source_pixels',
        'can_use_for_inference', 'can_create_derivative', 'can_export_composite',
        'can_export_source_pixels'
    )),
    decision text NOT NULL CHECK (decision IN ('ALLOW', 'DENY', 'REQUIRE_ATTESTATION')),
    attestation_id uuid REFERENCES tenant_local.license_attestation (attestation_id),
    bbox postgis.geometry(Polygon, 4326)
        CHECK (bbox IS NULL OR (postgis.ST_SRID(bbox) = 4326 AND postgis.ST_IsValid(bbox))),
    zoom smallint CHECK (zoom IS NULL OR zoom BETWEEN 0 AND 30),
    tiles text[] CHECK (tiles IS NULL OR cardinality(tiles) <= 256),
    -- The array representation lets the check reject NULL items, quoted items and nested arrays.
    CHECK (tiles IS NULL OR tiles::text ~ '^[{](-?[0-9]+/-?[0-9]+/-?[0-9]+(,-?[0-9]+/-?[0-9]+/-?[0-9]+)*)?[}]$'),
    raster_window text CHECK (
        raster_window IS NULL OR raster_window ~ '^[0-9]+,[0-9]+,0*[1-9][0-9]*,0*[1-9][0-9]*$'
    ),
    correlation_id text,
    occurred_at timestamptz NOT NULL,
    CHECK (event_kind <> 'ATTESTATION' OR attestation_id IS NOT NULL)
);

CREATE INDEX source_usage_audit_bbox_gist_idx
    ON tenant_local.source_usage_audit USING gist (bbox);
CREATE INDEX source_usage_audit_tenant_source_occurred_idx
    ON tenant_local.source_usage_audit (tenant_id, source_id, occurred_at);

ALTER TABLE tenant_local.source_usage_audit OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.source_usage_audit FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.source_usage_audit FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.source_usage_audit TO runtime_role;
