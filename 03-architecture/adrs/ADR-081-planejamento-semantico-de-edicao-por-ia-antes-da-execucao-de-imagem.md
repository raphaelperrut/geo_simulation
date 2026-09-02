# ADR-081 — Planejamento semântico de edição por IA antes da execução de imagem

- **Status:** Accepted
- **Data:** 2026-09-02
- **Decisores:** Owner, CTO/Tech Lead
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** AI
- **Classe:** Semantic planning and image execution separation
- **Issues:** FOUND-0034, FOUND-0037, FOUND-0038, FOUND-0039, FOUND-0040, FOUND-0041, GEO-0801, GEO-1003
- **Depende de:** ADR-025, ADR-028, ADR-029, ADR-030, ADR-031, ADR-033, ADR-053, ADR-070
- **Supersede / Amends:** Amends ADR-025, ADR-028, ADR-029, ADR-030, ADR-031, ADR-033, ADR-053 e ADR-070; não supersede nenhuma delas.
- **Registro:** 03-architecture/DECISION_REGISTER.md

## Contexto

A edição por imagem precisa separar interpretação semântica de execução de pixels.
O pedido do usuário, a seleção/AOI e o contexto estruturado precisam produzir um
plano validável antes de segmentação, compilação de prompt, roteamento e edição.
O modelo oficial Kimi K3 é multimodal, mas o runtime específico
`kimi-k3-in-c` expõe atualmente apenas execução textual/local: não há código para
o encoder visual e imagem não pode ser apresentada diretamente a esse backend.

## Drivers

- impedir que saída livre de LLM vire instrução executável;
- manter Planner, segmentação e editor substituíveis por capability;
- distinguir intenção de máscara do artefato raster de máscara;
- manter Qwen como executor da edição de imagem;
- tornar fallback, admissão e lineage auditáveis;
- falhar de forma explícita quando faltar contexto visual.

## Opções avaliadas

1. Acoplar o planner ao Qwen e deixar o mesmo modelo planejar e editar.
2. Fazer `kimi-k3-in-c` receber imagem mesmo sem suporte upstream.
3. Separar planning e pixel execution por contratos, capabilities e manifests.

A opção 3 foi escolhida. As opções 1 e 2 confundem responsabilidades e a opção
2 atribuiria capacidade inexistente ao runtime concreto.

## Decisão

Planning e pixel execution são estágios independentes. O fluxo normativo futuro é:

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

`PlannerResult.v1` é a saída estruturada do planner. O modelo concreto fica atrás
de `AIBackend` e do Capability Registry. `MaskPlan` contém intenção e hints, não
pixels. SAM/SAMGeo, admitido para `mask.segment.v1`, materializa o Mask Artifact.
`PromptPlan` passa pelo compilador e gera `PromptBundle` versionado. Só então o
AI Router pode admitir Qwen para `image.edit.v1`.

As capabilities estáveis são `edit.intent.interpret.v1`,
`edit.plan.generate.v1`, `mask.plan.generate.v1`, `prompt.plan.generate.v1`,
`mask.segment.v1` e `image.edit.v1`. IDs não contêm nomes de modelos.

Se faltar contexto para resolver referência visual, o resultado é
`VISUAL_CONTEXT_REQUIRED`; inferência inventada é proibida. Fallback nunca é
silencioso.

O Model Manifest de `kimi-k3-in-c` registra: upstream/model, revisão e hash do
checkpoint, licença do modelo e do engine, revisão do runtime, requisitos de
plataforma, precisão, storage footprint, memory preset, limites de contexto,
maturidade, benchmark, limitações e política de fallback. O runtime fica
`EXPERIMENTAL` e não é executável enquanto o hash completo do checkpoint e o
benchmark local de promoção não existirem.

## Consequências

- há um novo contrato público `PlannerResult.v1` no mecanismo canônico;
- ExecutionPlan passa a ordenar materialização de máscara e compilação de prompt;
- router, capability registry e manifest distinguem planner textual de modelo
  oficial multimodal;
- o Sprint 1.9 ganha planejamento, máscara e edição Qwen sem exigir Kimi dos
  demais backends;
- nenhuma funcionalidade runtime é declarada por esta ADR.

## Invariantes e restrições

- saída livre do LLM nunca é executável;
- `PlannerResult` deve validar antes de virar `ExecutionPlan`;
- `MaskPlan != Mask Artifact`;
- somente segmentador aprovado materializa máscara;
- Qwen executa somente após policy, capability, schema, máscara e PromptBundle;
- lineage inclui request, PlannerResult/hash, ModelManifest do planner, máscara/hash,
  PromptBundle/hash e ModelManifest do editor;
- promoção acima de `EXPERIMENTAL` exige benchmark real de latência, throughput,
  RAM, storage, cold start e custo operacional;
- não se atribui imagem de entrada a `kimi-k3-in-c` até suporte factual upstream.

## Migração e rollback

A migração é documental e compatível: adicionar o contrato v1, emendar contratos
existentes e planejar adapters futuros. Rollback antes da integração reverte os
arquivos desta branch. Depois da integração, usar branch dedicada e `git revert`;
não apagar ADR, evidência ou histórico.

## Evidências e validação

- modelo oficial e licença: https://github.com/MoonshotAI/Kimi-K3/tree/3cb39dfd32e51c3328e2e4b4af21341247d06c43
- checkpoint oficial: revisão `f831ab66814297da540d832a5235f8e904f29d06`;
- runtime C: https://github.com/FareedKhan-dev/kimi-k3-in-c/tree/117e9d29bde14db9742f54fb66a191fd0bf03903
- validators de contratos, Fases B/C/D/E/F/G e Final Readiness afetados;
- benchmark do projeto permanece `NOT_EXECUTED` e não autoriza promoção.

## Rastreabilidade

- Requisitos: `KIMI-FR-01` a `KIMI-FR-07` e `KIMI-NFR-01` em GEO-1003.
- Contratos: PlannerResult, PromptBundle, AIBackend, Capability Registry,
  Routing, ExecutionPlan e Model Manifest.
- Ocorrências: `GEO-1003@1.9`, `GEO-0801@1.9` e `GEO-0801@2.3`.
- ADRs emendadas: ADR-025, ADR-028, ADR-029, ADR-030, ADR-031, ADR-033,
  ADR-053 e ADR-070.
