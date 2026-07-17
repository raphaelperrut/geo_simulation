# Context Map

## Visão

```text
Identity ───────► Projects ───────► Editing ───────► Processing ───────► Storage
   │                 ▲   ▲              │   ▲             │   ▲             ▲
   │                 │   │              │   │             │   │             │
   └────► Catalog ───┘   └── Raster ───┘   └── AI ──────┘   └── Analysis ─┘
             │                ▲                 ▲                  ▲
             └──► Segmentation┴─────────────────┴──────────────────┘
```

As setas representam consumo de linguagem publicada, não imports de domínio. O código de domínio de um contexto nunca importa o código de domínio de outro.

## Relações normativas

| Upstream | Downstream | Padrão DDD | Integração | Linguagem publicada |
|---|---|---|---|---|
| Identity | todos os demais | Open Host Service / Published Language | claims, authorization decision, eventos de membership | TenantId, OrganizationId, SubjectId, RoleAssignment |
| Catalog | Projects | Customer–Supplier | API/eventos de fontes elegíveis | SourceId, SourceDescriptor, ProviderDecision |
| Catalog | Editing | Customer–Supplier | API/eventos de edit cases/templates | EditCaseVersion, TemplateVersion, policy snapshot |
| Catalog | AI | Customer–Supplier | API/eventos de template e licença | PromptTemplateRef, CapabilityRequirement |
| Projects | Editing | Customer–Supplier | API/eventos de scene/layer | ProjectId, SceneId, LayerReference |
| Raster | Editing | Conformist com ACL local | API de patch/grid e eventos | RasterDatasetId, GridSpec, PatchDescriptor |
| Raster | Segmentation | Conformist com ACL local | API de janela/patch | RasterDatasetId, GridSpec |
| Raster | Analysis | Conformist com ACL local | API de bandas/janelas | RasterDatasetId, BandDescriptor, GridSpec |
| Editing | Processing | Published Language | comando `RequestEditExecution`, eventos | EditRequestSnapshot, EditRevisionTarget |
| Segmentation | Processing | Published Language | comando `RequestSegmentationExecution` | SegmentationRequestSnapshot |
| Analysis | Processing | Published Language | comando `RequestAnalysisExecution` | AnalysisRequestSnapshot |
| AI | Processing | Open Host Service | route decision e invocation port | RouteDecision, ModelInvocationSpec |
| Processing | Storage | Customer–Supplier | Artifact API e eventos | ArtifactRegistration, ArtifactId, ObjectRef |
| Storage | todos os produtores/consumidores | Open Host Service | Artifact API/eventos | ArtifactDescriptor, lineage, retention state |

## Anti-Corruption Layers obrigatórias

- Keycloak/OIDC → Identity;
- WMS/WMTS/XYZ/STAC/HTTP e provedores externos → Catalog;
- GDAL/Rasterio/PROJ → Raster;
- Qwen, SAM, LaMa, SDXL, PowerPaint, Text2Earth e runtimes → AI;
- Celery/Redis e futuros schedulers → Processing;
- S3/MinIO/filesystem allowlisted → Storage;
- MapLibre, Terra Draw, web e QGIS → adapters de apresentação, sem regras de domínio.

## Process managers

Fluxos que atravessam três ou mais contextos pertencem a Processing. Eles guardam estado de coordenação, mas não reimplementam invariantes dos participantes. Exemplo: `EditExecutionSaga` recebe `EditRequested`, solicita route decision à AI, prepara patch via Raster, registra outputs em Storage e devolve `EditRevisionMaterialized` a Editing.
