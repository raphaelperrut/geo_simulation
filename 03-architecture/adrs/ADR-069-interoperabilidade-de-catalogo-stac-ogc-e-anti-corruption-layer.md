# ADR-069 — Interoperabilidade de catálogo via STAC/OGC e Anti-Corruption Layer

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Catalog
- **Classe:** External integration
- **Issues:** GEO-0304, GEO-2906, GEO-3202, FOUND-0033
- **Depende de:** ADR-024, ADR-037, ADR-048, ADR-062
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Fontes WMS/WMTS/XYZ/HTTP/STAC eram suportadas conceitualmente. Faltava decidir se esses modelos externos seriam o domínio interno ou adapters de integração.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- ACL/adapters para STAC e OGC
- Usar STAC Item como entity interna universal
- Implementar parser diferente dentro de cada context
- Copiar integralmente catálogos externos para Projects

## Decisão

- Catalog mantém modelo interno DataSource/SourceDescriptor/ProviderPolicy. STAC e protocolos OGC são Published Languages externos acessados por Anti-Corruption Layer no Remote Source Gateway.
- STAC Catalog/Collection/Item/Asset e capabilities WMS/WMTS são traduzidos para snapshots internos com URL, media type, roles, spatial/temporal extent, provider e policy references.
- IDs externos são preservados como `external_id` qualificado, nunca usados como ID interno sem namespace. Mudança externa é detectada por ETag/last-modified/hash quando disponível.
- Publicar STAC/OGC próprio é capability separada e não implícita no consumo. Toda captura/retenção segue policy.

## Consequências

- Interoperabilidade sem contaminar domínio.
- Adapters precisam acompanhar variações de providers.
- Permite trocar protocolo mantendo DataSource.
- Descoberta não equivale a ingestão.

## Invariantes e restrições

- Modelo externo não ganha write ownership interno.
- URL descoberta ainda passa por SSRF/policy.
- Snapshot registra origem e versão.
- External ID é namespaced.

## Migração e rollback

Adapter de provider pode ser desabilitado sem alterar DataSources já registrados. Snapshots históricos permanecem para auditoria.

## Evidências e validação

- fixtures STAC/WMS/WMTS
- provider variation tests
- SSRF/policy tests
- snapshot diff
- E2E custom source

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
