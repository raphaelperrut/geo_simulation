# Emendas normativas à ordem dos sprints

Estas emendas prevalecem sobre o sequenciamento histórico do roadmap v1.7, sem alterar seu arquivo-fonte.

- antes do Sprint 0.1: identidade, tenancy, Artifact, execução, ProviderPolicy, RemoteSourceGateway, retenção e modularidade aprovados;
- Sprint 0.1: linter arquitetural, dependency boundaries, CI de complexidade, secret scanning e dependency scanning;
- Sprint 0.2: `make doctor` verifica Keycloak/OIDC, tenancy, buckets, Redis, PostGIS, GDAL/PROJ, CUDA, policy engine e source gateway;
- Sprint 0.3: fecha ADRs bloqueantes antes de feature;
- Sprint 1.1: Organization, Principal, Membership, Artifact, WorkflowRun, Operation, Job e TaskAttempt desde o schema inicial;
- Sprint 1.2: Unit of Work, Transactional Outbox, idempotência, contract testing e ownership de schemas;
- Sprint 1.4: ProviderPolicy é bloqueio; attestation não concede direito;
- Sprint 1.6: COG canônico e tiles dinâmicos; tiles pré-gerados só por exceção medida;
- Sprint 1.8: retries idempotentes, leasing e cancelamento cooperativo;
- Sprint 1.9: router somente após Capability Registry e Execution Plan;
- Sprint 2.2: bloqueado até PromptBundle, Edit Case, Template Lifecycle, Slot Type System, Compatibility Policy e Sensitive Governance;
- Sprint 2.9: implementa UI e quotas; não introduz tenancy.
