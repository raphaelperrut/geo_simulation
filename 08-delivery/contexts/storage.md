# Backlog do Bounded Context Storage

**Type:** `generic`  
**Issues primárias:** `8`  
**Sprints relacionados:** `6`

Artefatos imutáveis, object refs, hashes, lineage e retenção.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0023](../issues/FOUND-0023.md) | Modelar Artifact e lineage | Processing;Raster | `bounded_context` |
| [FOUND-0024](../issues/FOUND-0024.md) | Definir política de retenção e garbage collection | Processing;Raster | `bounded_context` |
| [FOUND-0025](../issues/FOUND-0025.md) | Definir adapter S3/MinIO e naming seguro | Processing;Raster | `bounded_context` |
| [FOUND-0050](../issues/FOUND-0050.md) | Definir backup, restore e consistência | Identity;Processing | `bounded_context` |
| [GEO-0903](../issues/GEO-0903.md) | Persistir artefatos de job | Processing | `bounded_context` |
| [GEO-2304](../issues/GEO-2304.md) | Pacote de auditoria | Processing;Catalog;Identity | `bounded_context` |
| [GEO-2305](../issues/GEO-2305.md) | Metadados de proveniência em GeoTIFF/COG | Raster;Processing | `bounded_context` |
| [GEO-3302](../issues/GEO-3302.md) | Backup e disaster recovery | Identity;Processing | `operations` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
