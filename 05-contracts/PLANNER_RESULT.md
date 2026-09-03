# PlannerResult Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/planner-result.schema.json`](schemas/planner-result.schema.json)
- **ADR:** ADR-081

`PlannerResult.v1` é a única saída estruturada aceita do estágio de planejamento
semântico. Saída livre do LLM não é executável. O resultado deve validar contra o
schema antes de ser convertido em `ExecutionPlan`.

O fluxo normativo é:

```text
User request
→ Kimi Planner
→ PlannerResult
→ ExecutionPlan
→ MaskPlan
→ SAM/SAMGeo
→ Mask Artifact
→ PromptPlan
→ Template/Prompt Compiler
→ PromptBundle
→ AI Router
→ Qwen Image Edit
→ Artifact/quality/lineage
```

`mask_plan` contém intenção semântica e hints; nunca contém nem representa pixels
de máscara. Somente um backend admitido para `mask.segment.v1` pode materializar
o Mask Artifact. `prompt_plan` também não é entrada de execução: o compilador deve
produzir um `PromptBundle` versionado e validado.

Quando uma referência visual não puder ser resolvida pelo contexto estruturado,
`status` deve ser `VISUAL_CONTEXT_REQUIRED`; o planner não pode inventar a
referência. Fallback, replanejamento e troca de backend são sempre explícitos em
`warnings` e `provenance`. Quando `fallback_used=true`, `fallback_reason` é uma
string não vazia e `warnings` contém ao menos um item; sem fallback, warning não
é artificialmente obrigatório.

Capabilities estáveis, independentes de modelo:

- `edit.intent.interpret.v1`;
- `edit.plan.generate.v1`;
- `mask.plan.generate.v1`;
- `prompt.plan.generate.v1`;
- `mask.segment.v1`;
- `image.edit.v1`.
