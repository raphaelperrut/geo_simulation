-- FOUND-0015 / ADR-014 / ADR-038; owner: Identity; phase: EXPAND.
-- Apply atomically through the controlled migration process, once only.
-- No destructive down migration: retain data on application rollback.
BEGIN;
CREATE SCHEMA IF NOT EXISTS identity;
CREATE TABLE identity.tenant (
    tenant_id uuid PRIMARY KEY
);
CREATE TABLE identity.organization (
    tenant_id uuid NOT NULL REFERENCES identity.tenant (tenant_id),
    organization_id uuid NOT NULL,
    PRIMARY KEY (tenant_id, organization_id)
);
CREATE TABLE identity.principal (
    tenant_id uuid NOT NULL REFERENCES identity.tenant (tenant_id),
    principal_id uuid NOT NULL,
    kind text NOT NULL CHECK (kind IN ('human', 'service_account')),
    PRIMARY KEY (tenant_id, principal_id)
);
CREATE TABLE identity.user_identity (
    tenant_id uuid NOT NULL,
    principal_id uuid NOT NULL,
    issuer text NOT NULL CHECK (length(trim(issuer)) > 0),
    subject text NOT NULL CHECK (length(trim(subject)) > 0),
    PRIMARY KEY (tenant_id, issuer, subject),
    FOREIGN KEY (tenant_id, principal_id)
        REFERENCES identity.principal (tenant_id, principal_id)
);
CREATE TABLE identity.organization_membership (
    tenant_id uuid NOT NULL,
    organization_id uuid NOT NULL,
    membership_id uuid NOT NULL,
    principal_id uuid NOT NULL,
    -- Opaque Projects identifier: deliberately no FK or Project aggregate.
    project_id uuid,
    roles text[] NOT NULL CHECK (
        cardinality(roles) > 0 AND array_position(roles, NULL) IS NULL AND
        roles <@ ARRAY['owner','admin','project_manager','editor','analyst','viewer']::text[]
    ),
    valid_from timestamptz NOT NULL,
    valid_until timestamptz,
    PRIMARY KEY (tenant_id, organization_id, membership_id),
    FOREIGN KEY (tenant_id, organization_id)
        REFERENCES identity.organization (tenant_id, organization_id),
    FOREIGN KEY (tenant_id, principal_id)
        REFERENCES identity.principal (tenant_id, principal_id),
    CHECK (valid_until IS NULL OR valid_until > valid_from)
);
CREATE INDEX membership_principal_scope ON identity.organization_membership
    (tenant_id, organization_id, principal_id, project_id);
COMMIT;
