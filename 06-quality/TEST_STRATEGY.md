# Estratégia de testes

- **Arquitetura:** imports, ciclos, boundaries e ownership.
- **Domínio:** unit tests puros de invariantes.
- **Contratos:** producer/consumer, schemas válidos/inválidos e compatibilidade.
- **Persistência:** migrations, tenant isolation, UoW/outbox e replay.
- **Geoespacial:** CRS/transform/grid, pixel round-trip, COG e fixtures conhecidas.
- **Jobs:** estado, idempotência, retry, timeout e cancelamento.
- **IA:** adapters, manifests, routing determinístico e benchmarks reais.
- **Políticas:** allow/deny/attestation e export blocking.
- **Segurança:** authz, upload, secrets, dependencies, images e SBOM.
- **E2E:** fluxo completo com artefatos, audit, diagnostics e rollback.

Nenhum teste com mock prova integração externa real. Baselines e datasets de regressão são versionados e possuem proveniência.
