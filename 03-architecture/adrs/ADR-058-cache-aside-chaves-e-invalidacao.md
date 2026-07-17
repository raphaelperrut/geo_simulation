# ADR-058 — Cache-aside, chaves e invalidação

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Performance
- **Issues:** GEO-0605, GEO-2602, GEO-2902, GEO-2906
- **Depende de:** ADR-003, ADR-014, ADR-020
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Redis existia para Celery e havia CACHE_POLICY, mas faltava ADR que impedisse cache virar source of truth ou vazar dados entre tenants.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Cache-aside versionado e tenant-scoped
- Write-behind como persistência principal
- Cache global por URL sem escopo
- Sem cache em nenhuma camada

## Decisão

- Adotar cache-aside para reads, metadados derivados, tiles/previews e resultados de descoberta. Redis/cache nunca é source of truth de negócio.
- Chaves incluem tenant/escopo, contexto, resource/version/hash e parâmetros relevantes. Artefatos imutáveis podem usar TTL longo; dados mutáveis usam TTL curto e invalidação por evento/version.
- Decisões de autorização/policy podem ser cacheadas somente com subject, policy version e expiry curta; revogação crítica invalida/fecha fail-safe.
- Cache stampede usa locking/coalescing limitado. Miss ou indisponibilidade degrada para source of truth, salvo quando isso violar budget/policy.

## Consequências

- Redução de latência e custo.
- Complexidade de chaves/invalidação.
- Métricas de hit/miss/stale necessárias.
- Redis pode falhar sem perda de estado autoritativo.

## Invariantes e restrições

- Nenhuma chave omite tenant quando o dado é tenant-scoped.
- Cache não prolonga permissão revogada.
- Valor cacheado possui versão/fingerprint.
- Eviction nunca apaga dado autoritativo.

## Migração e rollback

Cache pode ser desabilitado por feature/config sem alterar semântica. Dados autoritativos permanecem em owners.

## Evidências e validação

- cross-tenant cache tests
- revocation test
- stale/version test
- load/stampede benchmark
- failure fallback

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
