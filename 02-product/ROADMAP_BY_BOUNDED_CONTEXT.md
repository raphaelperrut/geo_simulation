# Roadmap por Bounded Context — visão normativa

**Status:** `APPROVED / PHASE_C_REVALIDATED`

A sequência de sprints continua válida para execução temporal. Esta visão determina ownership de regras, dados, contratos e implementação. UI, API, workers, IA runtime, geospatial libraries, object storage and jobs infrastructure are delivery mechanisms or adapters—not domain partitions.

## Contextos

| Contexto | Tipo | Issues primárias | Sprints | Backlog |
|---|---|---:|---:|---|
| Identity | `generic` | 4 | 2 | [abrir](../08-delivery/contexts/identity.md) |
| Projects | `supporting` | 6 | 4 | [abrir](../08-delivery/contexts/projects.md) |
| Catalog | `supporting` | 31 | 11 | [abrir](../08-delivery/contexts/catalog.md) |
| Raster | `core` | 22 | 8 | [abrir](../08-delivery/contexts/raster.md) |
| Editing | `core` | 27 | 10 | [abrir](../08-delivery/contexts/editing.md) |
| Segmentation | `core` | 13 | 3 | [abrir](../08-delivery/contexts/segmentation.md) |
| AI | `supporting` | 25 | 11 | [abrir](../08-delivery/contexts/ai.md) |
| Storage | `generic` | 8 | 6 | [abrir](../08-delivery/contexts/storage.md) |
| Processing | `supporting` | 32 | 12 | [abrir](../08-delivery/contexts/processing.md) |
| Analysis | `core` | 10 | 4 | [abrir](../08-delivery/contexts/analysis.md) |

## Plataforma transversal

51 issues não possuem Bounded Context primário porque tratam de delivery/platform. [Abrir backlog](../08-delivery/contexts/platform.md).

## Regra de decomposição

Cada sprint pode atravessar contextos, mas cada issue possui um único write owner. Uma issue cross-context deve conter slices explícitos e integrar-se por contrato/evento; não pode criar aggregate, repository ou schema compartilhado.
