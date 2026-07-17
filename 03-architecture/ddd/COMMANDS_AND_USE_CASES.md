# Commands, queries and use-case ownership

| Context | Representative commands | Representative queries | Write rule |
|---|---|---|---|
| Identity | CreateOrganization; GrantMembership; RevokeMembership | Authorize; GetMembership | only Identity mutates organization/membership |
| Projects | CreateProject; CreateScene; AttachLayerReference | GetProject; GetSceneComposition | stores references, never raster bytes |
| Catalog | RegisterSource; AttestLicense; ApproveTemplate | EvaluateProviderPolicy; ListEligibleEditCases | policy/template snapshots are versioned |
| Raster | RegisterRaster; PreparePatch; BuildTilePyramid; ComposeOverlay | ReadWindow; DescribeGrid | owns grid/raster semantics, not object lifecycle |
| Editing | StartEditSession; RequestEdit; AcceptRevision; RevertRevision | GetEditHistory; GetPreview | owns intent/revisions, not execution lifecycle |
| Segmentation | RequestSegmentation; CorrectClassification; VectorizeResult | GetSegmentationResult | owns semantic result lifecycle |
| AI | RegisterModel; PublishCapability; DecideRoute; BuildPromptBundle | GetCapability; ExplainRoute | owns model/routing language, not jobs |
| Storage | RegisterArtifact; LinkArtifact; ApplyRetention; DeleteExpiredArtifact | ResolveArtifact; GetLineage | owns immutable artifact registry/object refs |
| Processing | PlanWorkflow; QueueJob; RequestCancel; ReserveCompute; RequestExport | GetWorkflowStatus; GetUsage | coordinates processes; cannot mutate participant aggregates |
| Analysis | RequestAnalysis; IssueReport; CompareVersions | GetAnalysisResult | owns analytical definition/result semantics |

Commands are imperative requests and are not published as domain events. Cross-context commands are translated into a consumer-owned application port.
