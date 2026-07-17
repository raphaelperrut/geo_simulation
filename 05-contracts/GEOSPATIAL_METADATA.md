# Geospatial Metadata Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **Schemas:** `geospatial-reference.schema.json` (Raster) e `artifact.schema.json` (Storage)
- **ADRs:** ADR-020, ADR-022 e ADR-023

Complementa Artifact e GeospatialReference com footprint, tempo de aquisição/fonte, provider, band mapping, unidades, resolução estimada, lineage, método de resampling, quality flags, classificação real/sintética e validação de publicação. Metadados não podem contradizer o raster; inconsistência bloqueia publicação.
