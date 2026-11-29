ALTER TABLE tenant_local.project
    ADD COLUMN IF NOT EXISTS archived_at timestamptz;
