# File plan — FOUND-0061

**Status:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe baab837cc6dd.

A [issue excepcional](../../issues/exceptional/FOUND-0061.md) autoriza a
ocorrência PLATFORM sem sprint, milestone ou Project. O inventário abaixo
abrange o diff, inclusive as duas pontas dos arquivamentos.

`make audit-sync` reconcilia os status, os estados de file plan e as projeções.
Os planos da FOUND-0002 e da FOUND-0004 já registravam as modificações como
existentes. A reconciliação alcança essas linhas legadas e a de CODEOWNERS da
FOUND-0011, além das linhas da FOUND-0008, da FOUND-0018 e da GEO-0001.
O validador existente da Fase F só admite um caminho compartilhado já
presente como `PLANNED_NOT_CREATED` para uma ocorrência `NOT_STARTED`,
com colisão exata e um materializador anterior. A sincronização com as specs
colocou essas ocorrências em `DONE`, expondo 18 linhas que ainda usavam o
estado de planejamento. As linhas passam a registrar `MODIFY_EXISTING` e
`EXISTS`, preservando a identificação do materializador original de cada
caminho e a serialização registrada. O registro mantém as 68 colisões.

Em `validate_phase_f.py`, `is_applied_shared_modifier` já classifica a
combinação `MODIFY_EXISTING` + `EXISTS` em ocorrências `DONE` ou
`IMPLEMENTED_PENDING_CI` como modificação aplicada e exige um materializador
anterior. O teste `test_multiple_materializers_fail_in_full_validator`
continua a exigir o diagnóstico `shared path has multiple materializers:
/Makefile count=2`. O dado da segunda linha da mutação passa a usar
`CREATE_OR_MODIFY` para simular uma segunda materialização. Alterar somente o
estado para `EXISTS` nesse caso exercitaria uma modificação válida. O
validador, a asserção e o registro de colisões conservam suas regras.

`validate_final_readiness.py --update` atualiza a atestação de prontidão.

Os validadores da Fase G e de prontidão final exigem, respectivamente,
`/01-orchestration/FIRST_72_HOURS.md` e
`/01-orchestration/A0_1_IMPLEMENTATION_START_CHECKLIST.md`.
O simulador offline referencia
`/10-audit/ROADMAP_CONSOLIDATION_ISSUE_MAPPING_PROPOSAL_2026-10.csv` como
fixture. Esses três arquivos permanecem em seus endereços. A proposta de
verificação pós-edição permanece na arquitetura, pois a fonte consultada
não registra sua substituição. O caminho antigo da proposta de consolidação
serve de referência para o sentinel e aponta para a cópia histórica.

## Ampliação PHASE_F_ADMIN

| Categoria | Operação | Caminho | Owner |
| --- | --- | --- | --- |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/01-orchestration/CODEX_PROMPT_LIBRARY.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/01-orchestration/FIRST_72_HOURS.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/01-orchestration/starter-prompts/00-START-SPRINT.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/01-orchestration/starter-prompts/01-IMPLEMENT-TASK.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/01-orchestration/starter-prompts/02-QA-REVIEW.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/01-orchestration/starter-prompts/03-INTEGRATE.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/02-product/PERSONAS_EXTRACTED.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/02-product/ROADMAP_CONSOLIDATION_PROPOSAL_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/SPRINT_INDEX.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/08-delivery/briefs/FOUND-0008@A0.1.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/08-delivery/briefs/GEO-0001@0.1.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/08-delivery/briefs/GEO-0201@0.1.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/08-delivery/briefs/GEO-0202@0.1.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0004.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0008.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0011.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0018.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/GEO-0001.md` | PLATFORM |
| PHASE_F_ADMIN | `CREATE_NEW` | `/08-delivery/file-plans/exceptional/FOUND-0061.md` | PLATFORM |
| PHASE_F_ADMIN | `CREATE_NEW` | `/08-delivery/issues/exceptional/FOUND-0061.md` | PLATFORM |
| PHASE_F_ADMIN | `CREATE_NEW` | `/08-delivery/test-plans/exceptional/FOUND-0061.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/09-status/PROJECT_STATUS.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_F_SPRINT_BY_SPRINT_REPORT_V1_ARCHIVED.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_F_SPRINT_REVIEW_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_F_TECHNICAL_SURFACE_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_G_CONTROL_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_G_CTO_REVIEW_REPORT_V1_ARCHIVED.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_G_FINDINGS_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_G_INVESTMENT_GATE_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PHASE_G_RISK_HEATMAP_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PROJECT_V2_LOCAL_SCAN_AC_REVIEW_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PROJECT_V2_OFFLINE_DRY_RUN_VALIDATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/PROJECT_V2_READONLY_INVENTORY_PROCEDURE_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/ROADMAP_30_EPICS_OFFLINE_SIMULATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/ROADMAP_EPIC_ACCEPTANCE_CONTRACTS_30_PROPOSAL.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/ROADMAP_MILESTONE_RECONCILIATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/ROADMAP_SEMANTIC_EPIC_AND_CONSUMER_REVIEW_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/10-audit/architecture-doctor.json` | PLATFORM |
| PHASE_F_ADMIN | `CREATE_NEW` | `/10-audit/evidence/FOUND-0061/sem-sprint/review.json` | PLATFORM |
| PHASE_F_ADMIN | `GENERATED_UPDATE` | `/10-audit/final-readiness-validation.json` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/01-orchestration/CODEX_PROMPT_LIBRARY.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/01-orchestration/starter-prompts/00-START-SPRINT.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/01-orchestration/starter-prompts/01-IMPLEMENT-TASK.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/01-orchestration/starter-prompts/02-QA-REVIEW.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/01-orchestration/starter-prompts/03-INTEGRATE.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/02-product/PERSONAS_EXTRACTED.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/02-product/ROADMAP_CONSOLIDATION_PROPOSAL_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_F_ISSUE_REVIEW_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_F_SPRINT_BY_SPRINT_REPORT_V1_ARCHIVED.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_F_SPRINT_REVIEW_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_F_TECHNICAL_SURFACE_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_G_CONTROL_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_G_CTO_REVIEW_REPORT_V1_ARCHIVED.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_G_FINDINGS_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_G_INVESTMENT_GATE_MATRIX_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PHASE_G_RISK_HEATMAP_V1_ARCHIVED.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PROJECT_V2_LOCAL_SCAN_AC_REVIEW_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PROJECT_V2_OFFLINE_DRY_RUN_VALIDATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/PROJECT_V2_READONLY_INVENTORY_PROCEDURE_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/ROADMAP_30_EPICS_OFFLINE_SIMULATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/ROADMAP_EPIC_ACCEPTANCE_CONTRACTS_30_PROPOSAL.csv` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/ROADMAP_MILESTONE_RECONCILIATION_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/ROADMAP_SEMANTIC_EPIC_AND_CONSUMER_REVIEW_2026-10.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-0-1-preparacao-do-ambiente-estrutura.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-0-2-teste-e-validacao-do-ambiente.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-2-api-persistencia-e-runregistry-minimo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-6-tile-service-e-overlay-georreferenciado-reversivel.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-2-edit-case-registry-e-template-compiler.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-3-1-text2earth-inpainting-experimental.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_TO` | `/10-audit/history/phase-f-reviews-v1-archived/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-0-1-preparacao-do-ambiente-estrutura.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-0-2-teste-e-validacao-do-ambiente.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-2-api-persistencia-e-runregistry-minimo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-6-tile-service-e-overlay-georreferenciado-reversivel.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-2-edit-case-registry-e-template-compiler.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-3-1-text2earth-inpainting-experimental.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md` | PLATFORM |
| PHASE_F_ADMIN | `ARCHIVE_FROM` | `/10-audit/phase-f-reviews-v1-archived/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/tests/test_phase_f_shared_path_validation.py` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/tests/test_validate_architecture_docs.py` | PLATFORM |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/validate_architecture_docs.py` | PLATFORM |
