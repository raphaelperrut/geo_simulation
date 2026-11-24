# ADR-001 — MapLibre GL JS como biblioteca de mapa

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** PLATFORM
- **Classe:** Frontend technology
- **Issues:** GEO-0301, GEO-0302, GEO-0305, GEO-0306, GEO-0605, GEO-2201
- **Depende de:** ADR-037, ADR-073
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **maplibre gl js como biblioteca de mapa**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para maplibre gl js como biblioteca de mapa;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- MapLibre GL JS como engine cartográfica principal
- OpenLayers como engine principal
- Leaflet com extensões para raster/vetor
- Renderer WebGL proprietário

## Decisão

**MapLibre GL JS.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- OpenLayers foi descartado como engine principal. Terra Draw cobre geometrias e um canvas raster próprio cobre máscara/pintura.

## Invariantes e restrições

- MapLibre não recebe regra de domínio; styles/sources são adapters autorizados.
- Troca da engine não pode alterar contratos públicos nem semântica geoespacial.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- smoke de inicialização e renderização MapLibre
- E2E sources/layers/antes-depois
- teste de substituibilidade do adapter

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-01`.

- issues: `GEO-0301, GEO-0302, GEO-0305, GEO-0306, GEO-0605, GEO-2201`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-037, ADR-073;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
