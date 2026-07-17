# ADR-051 — Pipeline raster de patches, tiling, overlap e mosaicagem

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Raster
- **Classe:** Geospatial processing
- **Issues:** GEO-0504, GEO-0508, GEO-0601, GEO-0602, GEO-1601, GEO-2901, GEO-2907
- **Depende de:** ADR-023, ADR-031, ADR-050, ADR-060
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Patches, tiles e mosaicagem apareciam em sprints diferentes. Era necessário fixar a semântica de janela, contexto, overlap, composição e preservação outside-mask.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Patches determinísticos alinhados à grade com overlap explícito
- Recortar imagens arbitrariamente por pixels de tela
- Redimensionar toda ROI para o tamanho do modelo
- Mosaicar por média sem máscara/feather registrado

## Decisão

- Raster owns a especificação de patch/tile; Processing orquestra a execução. Cada patch registra janela na grade-fonte, padding, halo/contexto, overlap, transform, nodata e fingerprint.
- ROI acima do budget é dividida determinística e reprodutivelmente. A ordem de composição, feather/blend, prioridade e tratamento de borda constam do ExecutionPlan.
- Somente pixels dentro da máscara mais dilatação/feather declarados podem mudar. O produto final retorna à grade-alvo com erro máximo definido na NFR.
- Resultados intermediários por tile são Artifacts; mosaicagem cria novo Artifact e relatório de seam/coverage. Retry de tile não recompõe efeitos já aceitos.

## Consequências

- Escala para ROIs grandes e backends de tamanho limitado.
- Mais complexidade de borda e armazenamento temporário.
- Comparabilidade entre execuções.
- Permite paralelismo seguro por tile.

## Invariantes e restrições

- Nenhum patch perde sua referência à grade-fonte.
- Overlap/feather nunca é implícito.
- Composição é determinística para o mesmo conjunto ordenado de inputs.
- Outside-mask é validado antes da publicação.

## Migração e rollback

Reexecutar com versão anterior da estratégia cria novo derivado. Artefatos por tile e parâmetros permitem reconstrução e comparação.

## Evidências e validação

- golden fixtures de borda
- mosaicagem sem seams acima do limiar
- teste de retry/idempotência
- teste de alinhamento ≤0,5 pixel
- benchmark 1 bilhão de pixels condicionado à issue

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
