# Histórico imutável de edições

**Princípio:** undo/redo não é pilha destrutiva.

```text
EditRevision
- edit_revision_id
- tenant_id / organization_id / project_id
- parent_revision_id
- artifact_id
- operation_id
- status
- created_at / created_by
```

Cada edição cria `EditRevision` imutável. Undo apenas altera a referência `active_revision_id`; redo navega para descendente conhecido; uma nova edição após undo cria branch. Revisões anteriores, artefatos e lineage não são apagados. Comparação, variações, auditoria e merge futuro usam o grafo.
