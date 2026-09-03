# Ownership dos contratos públicos

`PLATFORM` nesta tabela é um registry de convenções, não Bounded Context. Os contratos de negócio pertencem ao producer context; `05-contracts/` é bundle gerado.

| Arquivo | Owner | Fonte canônica |
|---|---|---|
| `IDENTITY_PUBLIC.md` | `Identity` | `contexts/identity/contracts-public/IDENTITY_PUBLIC.md` |
| `PROJECTS_PUBLIC.md` | `Projects` | `contexts/projects/contracts-public/PROJECTS_PUBLIC.md` |
| `PROVIDER_POLICY.md` | `Catalog` | `contexts/catalog/contracts-public/PROVIDER_POLICY.md` |
| `REMOTE_SOURCE.md` | `Catalog` | `contexts/catalog/contracts-public/REMOTE_SOURCE.md` |
| `EDIT_CASE_REGISTRY.md` | `Catalog` | `contexts/catalog/contracts-public/EDIT_CASE_REGISTRY.md` |
| `TEMPLATE_LIFECYCLE.md` | `Catalog` | `contexts/catalog/contracts-public/TEMPLATE_LIFECYCLE.md` |
| `GEOSPATIAL_REFERENCE.md` | `Raster` | `contexts/raster/contracts-public/GEOSPATIAL_REFERENCE.md` |
| `GEOSPATIAL_METADATA.md` | `Raster` | `contexts/raster/contracts-public/GEOSPATIAL_METADATA.md` |
| `EDITING_PUBLIC.md` | `Editing` | `contexts/editing/contracts-public/EDITING_PUBLIC.md` |
| `SEGMENTATION_PUBLIC.md` | `Segmentation` | `contexts/segmentation/contracts-public/SEGMENTATION_PUBLIC.md` |
| `AI_BACKEND.md` | `AI` | `contexts/ai/contracts-public/AI_BACKEND.md` |
| `CAPABILITY_REGISTRY.md` | `AI` | `contexts/ai/contracts-public/CAPABILITY_REGISTRY.md` |
| `MODEL_MANIFEST.md` | `AI` | `contexts/ai/contracts-public/MODEL_MANIFEST.md` |
| `PLANNER_RESULT.md` | `AI` | `contexts/ai/contracts-public/PLANNER_RESULT.md` |
| `PROMPT_BUNDLE.md` | `AI` | `contexts/ai/contracts-public/PROMPT_BUNDLE.md` |
| `ROUTING.md` | `AI` | `contexts/ai/contracts-public/ROUTING.md` |
| `ARTIFACTS.md` | `Storage` | `contexts/storage/contracts-public/ARTIFACTS.md` |
| `WORKFLOW_EXECUTION.md` | `Processing` | `contexts/processing/contracts-public/WORKFLOW_EXECUTION.md` |
| `EXECUTION_PLAN.md` | `Processing` | `contexts/processing/contracts-public/EXECUTION_PLAN.md` |
| `JOBS.md` | `Processing` | `contexts/processing/contracts-public/JOBS.md` |
| `QUALITY_GATE.md` | `Processing` | `contexts/processing/contracts-public/QUALITY_GATE.md` |
| `ANALYSIS_PUBLIC.md` | `Analysis` | `contexts/analysis/contracts-public/ANALYSIS_PUBLIC.md` |
| `IDENTITY_PUBLIC.md` | `Identity` | `contexts/identity/contracts-public/IDENTITY_PUBLIC.md` |
| `PROJECTS_PUBLIC.md` | `Projects` | `contexts/projects/contracts-public/PROJECTS_PUBLIC.md` |
| `EDITING_PUBLIC.md` | `Editing` | `contexts/editing/contracts-public/EDITING_PUBLIC.md` |
| `SEGMENTATION_PUBLIC.md` | `Segmentation` | `contexts/segmentation/contracts-public/SEGMENTATION_PUBLIC.md` |
| `ANALYSIS_PUBLIC.md` | `Analysis` | `contexts/analysis/contracts-public/ANALYSIS_PUBLIC.md` |
| `API.md` | `PLATFORM` | `platform/contracts-kernel/contracts-public/API.md` |
| `EVENTS.md` | `PLATFORM` | `platform/contracts-kernel/contracts-public/EVENTS.md` |
| `ERRORS.md` | `PLATFORM` | `platform/contracts-kernel/contracts-public/ERRORS.md` |

`ARTIFACTS.md` v2.1 continua `producer-owned` por `Storage`: classificação e
attestations de provenance sintética integram a identidade/lineage do
`Artifact`. `Processing` coordena o `ExportRun`/`PublicationRun` e aplica o
export gate consumindo esse contrato; isso não transfere ownership nem cria
categoria contratual adicional.
