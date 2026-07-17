# Backlog do Bounded Context Catalog

**Type:** `supporting`  
**Issues primárias:** `31`  
**Sprints relacionados:** `11`

Fontes, políticas de provedor, licenças, casos de edição, templates e elegibilidade.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0032](../issues/FOUND-0032.md) | Materializar Provider Policy Contract | Raster;Storage | `bounded_context` |
| [FOUND-0033](../issues/FOUND-0033.md) | Materializar Remote Source Gateway Contract | Raster;Storage | `bounded_context` |
| [FOUND-0035](../issues/FOUND-0035.md) | Materializar Edit Case Registry Contract | Editing;AI | `bounded_context` |
| [FOUND-0036](../issues/FOUND-0036.md) | Materializar Template Lifecycle Contract | Editing;AI | `bounded_context` |
| [GEO-0102](../issues/GEO-0102.md) | Modelar DataSource e ProviderPolicy | Identity | `bounded_context` |
| [GEO-0103](../issues/GEO-0103.md) | Modelar LicenseAttestation | Identity | `bounded_context` |
| [GEO-0106](../issues/GEO-0106.md) | Modelar EditCaseTemplate e CaseRegistry | Editing;AI | `bounded_context` |
| [GEO-0205](../issues/GEO-0205.md) | Endpoints de fonte de dados | — | `bounded_context` |
| [GEO-0208](../issues/GEO-0208.md) | Persistência do Edit Case Registry | AI | `bounded_context` |
| [GEO-0209](../issues/GEO-0209.md) | Endpoint de compilação de template | AI | `bounded_context` |
| [GEO-0303](../issues/GEO-0303.md) | Adicionar Google Satellite como camada padrão | Raster | `presentation_adapter` |
| [GEO-0304](../issues/GEO-0304.md) | Adicionar WMS/WMTS/XYZ customizado | Raster | `presentation_adapter` |
| [GEO-0401](../issues/GEO-0401.md) | Modal de responsabilidade | Identity;Processing | `bounded_context` |
| [GEO-0402](../issues/GEO-0402.md) | Persistir LicenseAttestation | Identity;Processing | `bounded_context` |
| [GEO-0403](../issues/GEO-0403.md) | Bloqueio server-side | Identity;Processing | `bounded_context` |
| [GEO-0404](../issues/GEO-0404.md) | Audit log de fonte externa | Identity;Processing | `bounded_context` |
| [GEO-1303](../issues/GEO-1303.md) | Presets técnicos | Editing;AI | `bounded_context` |
| [GEO-1607](../issues/GEO-1607.md) | Quality gates por template | Processing;Editing;AI | `bounded_context` |
| [GEO-2406](../issues/GEO-2406.md) | Biblioteca de prompts | AI;Editing | `bounded_context` |
| [GEO-2409](../issues/GEO-2409.md) | Wizard de criação de caso de uso | Editing;AI | `bounded_context` |
| [GEO-2410](../issues/GEO-2410.md) | Galeria de casos de uso | Editing;AI | `bounded_context` |
| [GEO-2707](../issues/GEO-2707.md) | Harness por template de caso de uso | Processing;AI | `quality` |
| [GEO-2801](../issues/GEO-2801.md) | Revisar políticas por fonte | Identity;Processing;Storage | `governance` |
| [GEO-2802](../issues/GEO-2802.md) | Bloqueios de exportação | Identity;Processing;Storage | `governance` |
| [GEO-2803](../issues/GEO-2803.md) | Metadados de simulação | Identity;Processing;Storage | `governance` |
| [GEO-2804](../issues/GEO-2804.md) | Termos internos | Identity;Processing;Storage | `governance` |
| [GEO-2805](../issues/GEO-2805.md) | Governança de templates sensíveis | Identity;Processing;Storage | `governance` |
| [GEO-2905](../issues/GEO-2905.md) | Registro local de arquivo grande | Storage;Raster | `bounded_context` |
| [GEO-2906](../issues/GEO-2906.md) | Registro operacional WMS/XYZ | Raster | `bounded_context` |
| [GEO-3202](../issues/GEO-3202.md) | E2E sobre WMS/WMTS/XYZ custom | Raster;Processing | `e2e` |
| [GEO-3203](../issues/GEO-3203.md) | E2E sobre Google Satellite | Raster;Processing | `e2e` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
