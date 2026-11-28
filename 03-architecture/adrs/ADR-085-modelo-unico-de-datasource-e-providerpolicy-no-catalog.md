# ADR-085 — Modelo único de DataSource e ProviderPolicy no Catalog

- **Status:** Accepted
- **Data:** 2026-11-28
- **Decisores:** Owner (@raphaelperrut)
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** Catalog
- **Classe:** Correção arquitetural de contexto
- **Issues:** FOUND-0032, GEO-0102
- **Depende de:** ADR-009, ADR-015, ADR-024, ADR-041
- **Supersede / Amends:** Amends o contrato `geo-0102-datasource-providerpolicy` (1.0.0 → 2.0.0) sem alterar `PROVIDER_POLICY.md`, que permanece byte-idêntico.
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

O contexto Catalog tinha dois modelos com os mesmos nomes. `domain/provider_policy.py`
(FOUND-0032) segue o contrato público `PROVIDER_POLICY.md` e o schema compartilhado, e
tem um `DataSource` mínimo (UUIDv7, `provider_id`, `tenant_id`). O módulo
`geo_0102_modelar_datasource_e_providerpolicy.py` (GEO-0102) definia um `ProviderPolicy`
paralelo (`allows_cache`, `allows_derivatives`, `allowed_kinds`) e o `DataSource` agregado
completo (escopo, kind, location, GeoSpec). A duplicação estava registrada na allowlist de
`tools/architecture/check_duplicate_types.py`. A GEO-0203 persistirá ambos e não pode
escolher entre dois modelos.

## Drivers

- `PROVIDER_POLICY.md` é a autoridade de interface (AGENTS.md) e não pode mudar nesta issue.
- Fail-closed: capacidade ausente ou falsa nega; attestation nunca concede direito.
- Uma única fonte de decisão de política (sem reimplementar regra no agregado).
- Nenhuma alteração de schema, migration, workflow ou persistência.

## Opções avaliadas

- A: manter os dois modelos com a allowlist (rejeitada: bloqueia GEO-0203);
- B: ProviderPolicy da GEO-0102 canônico (rejeitada: exigiria mudar o contrato público);
- C: ProviderPolicy da FOUND-0032 canônico e DataSource da GEO-0102 canônico, com as regras
  exclusivas da GEO-0102 absorvidas pelo agregado (escolhida);
- D: terceiro modelo/abstração intermediária (rejeitada: prematura).

## Decisão

Adotar a opção C.

1. `ProviderPolicy` e `LicenseAttestation` vivem só em `domain/provider_policy.py`, com os
   campos do contrato público. `default_decision` passa a ter default `DENY`. Um único método,
   `ProviderPolicy.evaluate(capability, at, attestation)`, lê vigência, attestation e
   capacidades e devolve `ALLOW`, `DENY` ou `REQUIRE_ATTESTATION`.
2. `DataSource` vive só em `domain/data_source.py` (agregado GEO-0102) e absorve a
   identidade publicada pela FOUND-0032/0033: `data_source_id` (UUIDv7), `provider_id` e
   `tenant_id` (= `scope.tenant_id`). A dependência é unidirecional: DataSource → ProviderPolicy.
3. `allowed_kinds` deixa de existir na política. A permissão por `SourceKind` é regra
   estrutural do agregado (`KIND_CAPABILITIES`): cada kind exige capacidades da política
   (fontes remotas: `can_view`; arquivos/MBTiles: + `can_persist_source_pixels`; mosaico local:
   + `can_create_derivative`). Kind sem regra é negado.
4. `DataSource.check_policy(policy, at, attestation)` é o único ponto de enforcement:
   tenant diferente → `CrossTenantAccessError` (antes de qualquer outra verificação); vínculo
   de policy/provider divergente, capacidade negada, vigência expirada ou attestation ausente →
   `PolicyViolationError`. `CrossTenantAccessError` passa a ser definido no domínio.
5. `allows_cache` → `can_cache_temporarily` + `maximum_cache_ttl_seconds`;
   `allows_derivatives` → `can_create_derivative`; `requires_license_attestation` →
   `required_attestation`. O novo contrato GEO-0102 2.0.0 registra a matriz campo a campo.
6. As duas entradas `catalog` da allowlist de duplicação são removidas.

## Consequências

- Breaking para o contrato GEO-0102 1.0.0 (campos da política removidos); sem consumidores
  externos publicados (`consumers: Identity` usa só ids opacos). Depreciação e compatibilidade
  estão na tabela do contrato 2.0.0.
- A política passa a ser por tenant (contrato público), não por tenant + organização; o
  isolamento por organização permanece no agregado `DataSource` e no repositório de fontes.
  Política com `tenant_id` nulo (global) não é aceita por fonte de tenant (fail-closed) até
  decisão futura.
- `CatalogService.register_source` recebe `at` (relógio injetado) e `attestation` opcional.
- `source_id` (chave opaca local) e `data_source_id` (UUIDv7 publicado) coexistem; a GEO-0203
  decide a unificação na persistência.
- Dívida adiada (fora desta issue): UnitOfWork do adapter Postgres (GEO-0202@1.2) e renome de
  `processing.LogEntry`.

## Invariantes e restrições

- `PROVIDER_POLICY.md` e `schemas/provider-policy.schema.json` permanecem byte-idênticos.
- Um único `DataSource` e um único `ProviderPolicy` no Catalog; dependência DataSource → ProviderPolicy, sem ciclo.
- Fail-closed e `check_policy` como único ponto de enforcement; sem schema, migration, workflow ou persistência nesta decisão.

## Migração e rollback

Reverter o commit restaura os dois modelos e a allowlist; não há migração de dados.

## Evidências e validação

- testes `contexts/catalog/tests` (FOUND-0032 e GEO-0102), `tools/architecture/check_duplicate_types.py` sem entradas `catalog` na allowlist;
- `make audit-sync`, `10-audit/sync_contract_registry.py` e `10-audit/validate_final_readiness.py --check`.

## Rastreabilidade

Corretiva excepcional FOUND-0062 (issue GitHub #387, origem #382/#386, fora das 230 issues); FOUND-0032; GEO-0102; ADR-009; ADR-015; ADR-024; ADR-041; `contexts/catalog/contracts-public/PROVIDER_POLICY.md`; `platform/geo-primitives/contracts/geo_0102_modelar_datasource_e_providerpolicy.json`.
