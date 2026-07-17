# ADR-053 — Lifecycle de segmentação, classificação e vetorização

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Segmentation
- **Classe:** Domain pipeline
- **Issues:** GEO-0801, GEO-0802, GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904
- **Depende de:** ADR-020, ADR-023, ADR-028, ADR-032
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Segmentation, classificação e vetorização possuíam issues, mas faltava a decisão integrada sobre ownership, outputs, correções humanas, schemas de classe e formatos.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Runs separados e outputs imutáveis ligados por lineage
- Um único job genérico que muta mask/raster/vector
- Vetores gravados diretamente em Projects
- Resultado mantido apenas como overlay visual

## Decisão

- `SegmentationRun`, `ClassificationRun` e `VectorizationRun` são aggregates distintos do contexto Segmentation e referenciam inputs imutáveis.
- Masks e rasters classificados são Artifacts com CRS/grid, class schema versionado e confidence quando disponível. Correção manual gera nova revisão/Artifact.
- Vectorização registra algoritmo, parâmetros, reparos geométricos e lineage. GeoJSON é formato de API; GeoPackage e FlatGeobuf são exportações preferidas; Shapefile é somente compatibilidade.
- Projects recebe LayerReference; não escreve nem assume ownership dos resultados. Publicação/exportação passa por Processing e policy gates.

## Consequências

- Pipeline auditável e substituível por algoritmo.
- Mais entidades/runs.
- Correções humanas preservam origem automática.
- Formato interno não fica limitado pelo Shapefile.

## Invariantes e restrições

- Class schema é versionado e não reinterpretado in-place.
- Geometria inválida é rejeitada ou reparada com evidência.
- Resultado vetorial preserva CRS.
- Mask/raster/vector não são mutados para representar correção.

## Migração e rollback

Novos algoritmos criam runs derivados. Formatos antigos permanecem legíveis por adapters durante a janela de suporte.

## Evidências e validação

- fixtures de segmentação
- validação geométrica
- round-trip GeoJSON/GPKG/FGB
- E2E correction→vectorization→export

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
