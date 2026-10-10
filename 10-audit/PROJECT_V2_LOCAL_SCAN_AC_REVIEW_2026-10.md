# Auditoria local v2 — consumidores, AC e decisão de cutover

> Evidência recebida: `geo_simulation_local_audit_results_v2.zip` (snapshot fornecido pelo Owner). Relatório descritivo, sem atualização do GitHub Projects v2. Data: 2026-10-10.

## Integridade da varredura
- 1.534 arquivos examinados; 1.167 com ao menos uma correspondência; erros de leitura = 0.
- 230 de 230 dossiês encontrados; 230 cabeçalhos de critérios de aceite e 230 tabelas de ocorrências detectados.
- Contagens de hits são **linhas correspondentes**, não consumidores operacionais: 13.418 `sprint_literal`, 15 `sprint_catalog`, 2.173 `occurrence_authority`, 45 `milestone`, 1 `project_v2`.
- 26 épicos candidatos preenchidos e 230 vínculos canônicos preservados.
- O scan é lexical; não comprova análise de dependências dinâmicas, código externo ou execução dos contratos de aceite.

## Alerta FOUND-0007
O scanner marcou `CLOSURE_YES_NOT_FOUND` porque o texto da coluna é **`YES, após integração`**, não o token exato `YES`. Inspeção do dossiê confirma `FOUND-0007@A0.1`, `IMPLEMENTATION_OWNER` e encerramento condicionado à integração. Classificar como **falso positivo do parser**, e não ausência de autoridade. Não remover a condição de integração; a situação remota Done deve ser preservada como registro histórico.

## Consumidores e risco
- Os hits de sprint estão disseminados por dossiês, matrizes e documentação normativa. Reduzir 35 sprints sem aliases quebraria referências.
- `04-engineering/github/import_sprint_issues.py`: usa coluna `sprints` e milestones de sprint; necessita compatibilidade explícita antes de eventual migração.
- `04-engineering/github/bootstrap_repository.ps1`: administra milestones A0, não deve criar novos com base em nomes antigos sem governança.
- Catálogo `02-product/SPRINT_OUTCOMES_CATALOG.md` e `08-delivery/SPRINT_INDEX.md` são referências persistentes; mantê-los e criar visão consolidada, não substituir ou apagar.
- O hit `project_v2` isolado não equivale a inventário completo de dependências do Projects API. Nenhum consumidor automatizado adicional foi demonstrado pela varredura, mas a ausência de hits não prova inexistência de integrações externas.
- Arquivos excluídos pelo scanner e scripts dinâmicos exigem auditoria específica se estiverem no escopo de alteração.

## Revisão funcional
- O épico `EPIC-CAND-001-01` reúne 62 issues heterogêneas (FOUND A0 e GEO preparo); deve ser **dividido por resultados independentes** antes de aprovação semântica.
- O sprint consolidado 008 foi dividido em classificação raster (`GEO-1801..1803`) e vetorização (`GEO-1901..1904`).
- Para os demais épicos: atribuição é candidata; cada um requer contrato próprio de outcome, evidência E2E, dependências e critérios de entrada/saída. `ac_heading_detected` não é revisão humana de AC.
- Preservar todas as 245 ocorrências e closure owner conforme dossiês, inclusive os 13 desvios de milestones atuais.

## Contrato de migração e rollback — condições obrigatórias
1. **Somente adicionar:** criar, após autorização, campo separado `Delivery Sprint`; manter `Closure Sprint` com 35 opções e dados atuais imutáveis.
2. Snapshot pré-escrita autenticado e íntegro: project ID, field IDs, option IDs, item IDs, value IDs, status, milestone e labels, com SHA-256 e local seguro.
3. Dry-run 230/230 com mudança planejada por `project_item_id`, `field_id`, `old_value`, `new_option_id`; abortar se field/option/item não encontrado ou se houver divergência com snapshot.
4. Escrita serial/idempotente, allowlist de campos novos; não tocar status, milestones, issue closure, assignees nem texto histórico. Registrar journal com request ID, timestamp e resultado por item.
5. Rollback por journal inverso com compare-and-swap lógico: reverter **somente** valor ainda igual ao aplicado pelo plano, evitar apagar mudanças legítimas subsequentes de terceiros; em conflito, parar e gerar incidente.
6. Não migrar 23 itens extras para a lista de 230 sem classificação/aceite individual. Não apagar épicos históricos.
7. Validar aliases, sincronizadores, normativos, dependências por ocorrência e QA sentinela na branch.
8. Aprovação expressa do Owner para mutação remota; a PR #301 é apenas documentação. Separar merge documental de cutover, com gates independentes.

## Veredito
**NO-GO para cutover**, com avanço substancial da auditoria de cobertura. Próximo passo: decompor o épico 001, revisar AC funcional por épico e implementar um simulador de transações idempotentes sem permissão de escrita.
