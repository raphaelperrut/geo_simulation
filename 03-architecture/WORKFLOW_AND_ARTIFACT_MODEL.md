# Modelo normativo de execução e artefatos

## Hierarquia

```text
WorkflowRun
  └─ Operation [1..n]
       └─ Job [0..n]
            └─ TaskAttempt [1..n]

Artifact ──derived_from/uses/replaces/publishes──> Artifact
```

- `WorkflowRun`: intenção de usuário ou sistema, tenant-scoped e idempotente.
- `Operation`: etapa lógica do plano, com inputs/outputs esperados e quality gates.
- `Job`: unidade assíncrona roteada para fila/backend.
- `TaskAttempt`: tentativa física, com worker, timestamps, erro, métricas e logs.
- `Artifact`: saída imutável, hash, proveniência, classificação e metadados.

## Invariantes

1. Retry cria novo `TaskAttempt`, não novo `WorkflowRun`.
2. Replanejamento material cria nova versão de `ExecutionPlan`.
3. Publicação só referencia artefato que passou pelos gates exigidos.
4. Cancelamento é cooperativo e não apaga evidências já produzidas.
5. Transição de estado e evento correspondente pertencem ao mesmo UoW/outbox.
6. Lineage nunca depende apenas do nome de arquivo.
7. Em `AI_MODIFIED_VISUAL_IMAGE`, watermark e C2PA precedem os bytes finais;
   Artifact SHA-256 e DeliveryManifest são produzidos depois e precisam
   reconciliar exatamente o asset verificado.
8. Alterar marca, profile ou encoding depois do hash cria novo ExportRun e
   Artifact; falha de marking/provenance obrigatório bloqueia publicação.


## Ownership DDD

- `WorkflowRun`, `ExecutionPlan`, `Operation`, `Job` e `TaskAttempt`: Processing.
- `Artifact`, relações de lineage e retenção: Storage.
- Processing referencia `ArtifactId`; não altera aggregate Artifact diretamente.
- `EditOperation` de Editing é conceito distinto de `Operation` de Processing.
