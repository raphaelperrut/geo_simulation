-- GEO-0402 (GEO-2804 database part): versioned source terms and license attestation binding.
-- Purely additive: CREATE TABLE source_terms + ALTER TABLE license_attestation ADD COLUMN.
-- Rollback (manual, only before any row depends on it; never in production with data):
--   ALTER TABLE tenant_local.license_attestation
--       DROP CONSTRAINT license_attestation_terms_fk,
--       DROP CONSTRAINT license_attestation_terms_all_or_none,
--       DROP COLUMN bbox, DROP COLUMN accepted_capabilities,
--       DROP COLUMN terms_version, DROP COLUMN terms_id;
--   DROP TABLE tenant_local.source_terms;
--   DELETE FROM platform.schema_migrations WHERE version = '0006';
CREATE TABLE tenant_local.source_terms (
    tenant_id text NOT NULL CHECK (btrim(tenant_id) <> ''),
    terms_id text NOT NULL CHECK (btrim(terms_id) <> ''),
    version integer NOT NULL CHECK (version >= 1),
    text text NOT NULL CHECK (btrim(text) <> ''),
    license_text_hash text NOT NULL CHECK (license_text_hash ~ '^[0-9a-f]{64}$'),
    effective_from timestamptz NOT NULL,
    PRIMARY KEY (tenant_id, terms_id, version),
    UNIQUE (tenant_id, terms_id, version, license_text_hash)
);

ALTER TABLE tenant_local.license_attestation
    ADD COLUMN terms_id text,
    ADD COLUMN terms_version integer,
    ADD COLUMN accepted_capabilities text[],
    ADD COLUMN bbox postgis.geometry(Polygon, 4326);

-- Legacy rows keep NULLs; a new acceptance carries all three terms columns (bbox stays optional).
ALTER TABLE tenant_local.license_attestation
    ADD CONSTRAINT license_attestation_terms_all_or_none CHECK (
        (terms_id IS NULL AND terms_version IS NULL AND accepted_capabilities IS NULL)
        OR (terms_id IS NOT NULL AND terms_version IS NOT NULL
            AND accepted_capabilities IS NOT NULL
            AND btrim(terms_id) <> '' AND terms_version >= 1
            AND cardinality(accepted_capabilities) >= 1
            AND accepted_capabilities <@ ARRAY[
                'can_view', 'can_cache_temporarily', 'can_persist_source_pixels',
                'can_use_for_inference', 'can_create_derivative', 'can_export_composite',
                'can_export_source_pixels'
            ]::text[])
    ),
    ADD CONSTRAINT license_attestation_bbox_valid CHECK (
        bbox IS NULL OR (postgis.ST_SRID(bbox) = 4326 AND postgis.ST_IsValid(bbox))
    ),
    -- Same-tenant, same-hash target only; MATCH SIMPLE skips legacy rows (NULL terms columns).
    ADD CONSTRAINT license_attestation_terms_fk
        FOREIGN KEY (tenant_id, terms_id, terms_version, text_hash)
        REFERENCES tenant_local.source_terms (tenant_id, terms_id, version, license_text_hash)
        ON DELETE RESTRICT ON UPDATE RESTRICT;

CREATE INDEX license_attestation_bbox_gist_idx
    ON tenant_local.license_attestation USING gist (bbox);

ALTER TABLE tenant_local.source_terms OWNER TO migration_role;
REVOKE ALL ON TABLE tenant_local.source_terms FROM PUBLIC, runtime_role;
REVOKE UPDATE, DELETE ON TABLE tenant_local.source_terms FROM runtime_role;
GRANT SELECT, INSERT ON TABLE tenant_local.source_terms TO runtime_role;
