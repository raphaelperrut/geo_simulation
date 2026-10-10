# Proposta arquitetural — verificação pós-edição Kimi/Qwen

> Status: PROPOSTA / NÃO NORMATIVO. Complemento sugerido à ADR-081 e à GEO-1003; não declara capacidade de runtime implementada.

## Premissa técnica
ADR-081 já define o uso de Kimi para planejamento textual via PlannerResult, MaskPlan e PromptBundle, com SAM/SAMGeo materializando máscara e Qwen executando a edição. O runtime específico `kimi-k3-in-c` foi registrado no ADR-081 como experimental e sem encoder visual disponível. Não é elegível para verificação semântica com imagens até prova técnica e benchmark.

## Pipeline proposto

User request → Router/policy → Kimi planner (ou fallback explicitamente aceito) → PlannerResult.v1 validado → ExecutionPlan → MaskPlan → SAM/SAMGeo Mask Artifact → PromptBundle → AI Router → Qwen Image Edit → validação geométrica determinística → verificação multimodal por backend elegível → publicar, repetir com limite, bloquear ou exigir revisão humana.

## Capability independente

Definir `image.edit.verify.v1`, desacoplada de `edit.plan.generate.v1` e `image.edit.v1`. O verificador escolhido deve declarar suporte a entradas visuais no Capability Registry, Model Manifest, benchmark de cobertura semântica e limites de recurso. Não presumir que o modelo de planejamento seja capaz de visão.

## Contrato proposto: EditVerificationResult.v1
Campos mínimos: `schema_version`, `request_id`, `source_artifact_ref/hash`, `edited_artifact_ref/hash`, `mask_artifact_ref/hash`, `planner_result_ref/hash`, `verifier_model_manifest_ref/hash`, `geo_checks[]`, `semantic_checks[]`, `verdict`, `reason_codes[]`, `trace_id`, `timestamp`.
Vereditos possíveis: `PASS`, `RETRY`, `REVIEW_REQUIRED`, `FAIL`. Rejeitar schema inválido e resultado não verificável; não preencher confiança calibrada sem experimento de calibração.

## Gating e testes
- Validar CRS, grid, geotransform, dimensões, AOI, NoData e alteração fora da máscara antes de consultar o verificador visual.
- Comparar pedido, original, resultado e máscara; testar casos em que alteração atende, parcialmente atende, não atende ou altera área proibida.
- Registrar proveniência completa, latência, consumo, retries e fallbacks explícitos.
- Retry limitado e idempotente, sem reescrita silenciosa do ativo de origem; em caso de falha persistente, revisão humana.
- Definir datasets de referência e métricas de falso aceite/falsa rejeição; verificar permissões de transmissão de imagens, licenças e custos antes de usar serviço multimodal remoto.
- Um parecer semântico PASS não contorna falha geométrica.

## Governança
Refinar GEO-1003 apenas para o papel de planner; vincular a verificação posterior a uma issue de resultado próprio **somente após confirmar que não há uma issue canônica existente que a cubra**. Registrar decisão arquitetural apropriada e atualizar contratos, schemas, test-plans, matrizes e critérios antes do desenvolvimento de runtime.
