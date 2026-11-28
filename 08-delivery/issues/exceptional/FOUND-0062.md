# FOUND-0062 — Modelo único de DataSource e ProviderPolicy no catalog

- **Issue GitHub:** [#387](https://github.com/raphaelperrut/geo_simulation/issues/387)
- **Escopo:** CATALOG, corretiva excepcional de arquitetura com uma ocorrência e `closure_authority=YES`.
- **Sprint, milestone e Project:** N/A por autorização do Owner de 2026-11-28. Fora das 230 issues e 245 ocorrências.
- **Status de implementação:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe ed265471ec3a · `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` · `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.

## Objetivo

Eliminar os dois modelos homônimos de `DataSource`/`ProviderPolicy` no contexto catalog (FOUND-0032 × GEO-0102) antes da GEO-0203, que persiste ambos.

## Decisão

[ADR-085](../../../03-architecture/adrs/ADR-085-modelo-unico-de-datasource-e-providerpolicy-no-catalog.md): `ProviderPolicy` canônico é o da FOUND-0032 (contrato público `PROVIDER_POLICY.md` byte-idêntico); `DataSource` canônico é o agregado da GEO-0102 em `domain/data_source.py`, com `allowed_kinds` como regra estrutural do agregado e `check_policy` delegando ao `ProviderPolicy`. O contrato da GEO-0102 passa de 1.0.0 para 2.0.0 com tabela de compatibilidade e depreciação.

## Aceite

- Um único `DataSource` e um único `ProviderPolicy` no catalog; allowlist de `check_duplicate_types.py` sem entradas do catalog.
- `PROVIDER_POLICY.md` inalterado; contrato da GEO-0102 em nova versão com ADR-085 referenciado.
- Testes de comportamento de FOUND-0032 e GEO-0102 preservados (cross-tenant, bloqueios, GeoSpec, UUIDv7, attestation, vigência).
- `make test` e CI verdes; registros derivados via `make audit-sync`. Suíte completa e `make doctor` pendentes no CI do PR.

Sem alteração em `.github/workflows`, schema ou migrations. Consulte o [file plan](../../file-plans/exceptional/FOUND-0062.md), o [test plan](../../test-plans/exceptional/FOUND-0062.md) e a [evidência local](../../../10-audit/evidence/FOUND-0062/sem-sprint/review.json).
