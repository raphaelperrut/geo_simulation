# Context Map

- **Issue:** GEO-0002 (#132), ocorrência `GEO-0002@0.3`
- **Fonte normativa:** `03-architecture/ddd/CONTEXT_MAP.md` e `03-architecture/ddd/CONTEXT_INTEGRATION_MATRIX.csv`. Este documento é um resumo e, se divergir, a fonte prevalece.
- **Contextos e regra de dependência:** [`ddd.md`](ddd.md)

```text
Identity ───────► Projects ───────► Editing ───────► Processing ───────► Storage
   │                 ▲   ▲              │   ▲             │   ▲             ▲
   │                 │   │              │   │             │   │             │
   └────► Catalog ───┘   └── Raster ───┘   └── AI ──────┘   └── Analysis ─┘
             │                ▲                 ▲                  ▲
             └──► Segmentation┴─────────────────┴──────────────────┘
```

As setas representam consumo de linguagem publicada, não imports de domínio.

| Upstream | Downstream | Padrão DDD | Linguagem publicada |
|---|---|---|---|
| Identity | todos os demais | Open Host Service / Published Language | TenantId, OrganizationId, SubjectId, RoleAssignment |
| Catalog | Projects | Customer–Supplier | SourceId, SourceDescriptor, ProviderDecision |
| Catalog | Editing | Customer–Supplier | EditCaseVersion, TemplateVersion, policy snapshot |
| Catalog | AI | Customer–Supplier | PromptTemplateRef, CapabilityRequirement |
| Projects | Editing | Customer–Supplier | ProjectId, SceneId, LayerReference |
| Raster | Editing, Segmentation, Analysis | Conformist com ACL local | RasterDatasetId, GridSpec, PatchDescriptor, BandDescriptor |
| Editing | Processing | Published Language | EditRequestSnapshot, EditRevisionTarget |
| Segmentation | Processing | Published Language | SegmentationRequestSnapshot |
| Analysis | Processing | Published Language | AnalysisRequestSnapshot |
| AI | Processing | Open Host Service | RouteDecision, ModelInvocationSpec |
| Processing | Storage | Customer–Supplier | ArtifactRegistration, ArtifactId, ObjectRef |
| Storage | produtores/consumidores | Open Host Service | ArtifactDescriptor, lineage, retention state |

Integração: contrato publicado, port local, evento versionado e outbox. Nunca import de `domain` ou `application` entre contextos. Fluxos com três ou mais contextos pertencem a Processing (process manager).
