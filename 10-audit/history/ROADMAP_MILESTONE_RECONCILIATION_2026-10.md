# Reconciliação remota de milestones e encerramento — 2026-10-10

> Atualização 2026-11-13: o Project v2 remoto já reflete a consolidação; estado observado e decisões do Owner em [PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md](../PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md). Este documento permanece como registro histórico da proposta.

> Status: RELATÓRIO DE AUDITORIA, sem atualização dos dados remotos e sem cutover autorizado.

## Inventário
- Matriz canônica do PR: 230 IDs e 245 ocorrências.
- Todos os 230 IDs estão presentes entre as issues consultadas do GitHub.
- 230 issues canônicas mapeadas: 220 abertas, 10 fechadas (a contagem inicial bruta de busca incluiu dois itens adicionais com título no mesmo padrão).
- Todas as 230 issues têm milestone no GitHub.
- A API de issues revela **35 títulos distintos de milestone**, ainda que a consulta direta da coleção de milestones não seja admitida pela conexão.
- O Project v2 (campos/itens) não está disponível entre as ações atuais da conexão; seus valores permanecem NÃO VERIFICADOS.

## Desvios entre milestone do item e autoridade documental de encerramento
| Issue | Sprint de fechamento legado | Macro-sprint de fechamento proposto | Observação |
|---|---|---|---|
| GEO-0004 | 0.2 | 001 | milestone no Sprint 05 (0.1) |
| GEO-0005 | 0.3 | 001 | milestone no Sprint 05 (0.1) |
| GEO-0201 | 1.2 | 002 | milestone no Sprint 05 (0.1); scaffold e validação em 0.1/0.2 |
| GEO-0202 | 1.2 | 002 | milestone no Sprint 05 (0.1); scaffold e validação em 0.1/0.2 |
| GEO-2705 | 1.11 | 006 | milestone no Sprint 06 (0.2); smoke parcial |
| GEO-0801 | 2.3 | 007 | milestone no Sprint 16 (1.9); enabling slice anterior |
| GEO-2304 | 2.8 | 009 | milestone no Sprint 18 (1.11); MVP baseline parcial |
| GEO-2406 | 2.9 | 009 | milestone no Sprint 21 (2.2); backend parcial |
| GEO-2902 | 3.4 | 012 | milestone no Sprint 30 (2.11); RC baseline parcial |
| GEO-2903 | 3.4 | 012 | milestone no Sprint 30 (2.11); RC baseline parcial |
| GEO-2905 | 3.4 | 012 | milestone no Sprint 30 (2.11); RC baseline parcial |
| GEO-2906 | 3.4 | 012 | milestone no Sprint 30 (2.11); RC baseline parcial |
| GEO-2907 | 3.4 | 012 | milestone no Sprint 30 (2.11); RC baseline parcial |

## Implicações e controles
1. Um milestone GitHub não representa necessariamente closure authority. A migração precisa introduzir semântica distinta para `first_delivery_sprint`, `closure_sprint` e `occurrence_role`.
2. Não há aprovação para mover automaticamente as 13 issues ou os demais itens.
3. Histórico concluído (FOUND e demais itens) é imutável por padrão.
4. Os 35 épicos semânticos atuais não devem ser excluídos nem renumerados antes de aliases e migração idempotente auditável.
5. Antes da implementação no GitHub Projects: obter inventário do Project v2 (ID, campos, valores atuais, IDs de item, status), reconciliar contra a matriz e criar prévia de diff e rollback por item.
6. A associação de 26 épicos funcionais proposta no PR ainda exige validação semântica por issue, não apenas associação via sprint legado.
7. Abrir uma revisão de modelagem de milestone vs. capacidade: evitar implicitamente que "uma issue em um milestone" denote o seu encerramento quando o trabalho atravessa vários incrementos.

## Critérios mínimos para cutover
- Campos Project v2 e milestones inventariados e exportados.
- Cada issue tem closure authority única e evidências por ocorrência.
- Nenhum vínculo normativo órfão, ciclo novo ou perda de histórico.
- Regras de sincronização e validadores atualizados de modo compatível.
- Dry-run produz relatório da diferença antes/depois e plano de rollback.
- Aprovação expressa do Owner para a migração remota.

**Decisão atual: NO-GO para cutover, GO para revisão documental.**
