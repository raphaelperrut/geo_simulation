-- Retain the published manifest and version when withdrawing. Both CHECKs
-- validate existing rows. The partial unique index continues to reserve the key.
ALTER TABLE tenant_local.overlay_publication
    DROP CONSTRAINT overlay_publication_state_check,
    DROP CONSTRAINT overlay_publication_check,
    ADD CONSTRAINT overlay_publication_state_check
        CHECK (state IN ('CREATED', 'PUBLISHING', 'PUBLISHED', 'FAILED', 'WITHDRAWN')),
    ADD CONSTRAINT overlay_publication_check
        CHECK ((state IN ('PUBLISHED', 'WITHDRAWN')) = (manifest IS NOT NULL));
