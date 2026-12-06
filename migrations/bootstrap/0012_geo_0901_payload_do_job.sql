-- GEO-0901: payload for Processing handlers. The existing table owner and grants apply.
-- Rollback (manual, only on an empty local scaffold, after reverting the writer):
--   ALTER TABLE tenant_local.processing_job DROP COLUMN payload;
--   DELETE FROM platform.schema_migrations WHERE version = '0012';
ALTER TABLE tenant_local.processing_job
    ADD COLUMN payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    ADD CONSTRAINT processing_job_payload_check
        CHECK (jsonb_typeof(payload) = 'object' AND octet_length(payload::text) <= 16384);
