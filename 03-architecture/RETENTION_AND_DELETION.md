# Política normativa de retenção e exclusão

**ADR:** ADR-021. **Baseline de requisito:** Fase B.

| Classe | Uso | TTL baseline | Backup | Exclusão |
|---|---|---:|---|---|
| `ephemeral` | temporários e previews | 24 h | não | automática e idempotente |
| `job_intermediate_success` | intermediários de job concluído | 7 dias | não | GC após lineage confirmado |
| `diagnostic_failed` | falhas e bundles sanitizados | 30 dias | opcional | policy + GC |
| `project` | fontes permitidas, overlays e exports | vida do projeto + 30 dias após exclusão autorizada | sim | solicitação + GC |
| `logs` | logs de aplicação sanitizados | 90 dias | não | automática |
| `traces` | tracing distribuído | 30 dias | não | automática |
| `audit` | eventos e bundles de auditoria | 5 anos | sim | somente por política aprovada |
| `backup` | cópias de recuperação | 35 dias | n/a | expiração controlada |
| `legal_hold` | preservação jurídica | sem TTL | sim | bloqueada até liberação formal |
| `benchmark` | datasets/evidências aprovadas | versionada | sim | owner + impacto de reprodutibilidade |
| `model_cache` | checkpoints e caches | 30 dias sem uso | opcional | LRU/GC com manifest preservado |

GC usa marcação e varredura, respeita lineage, referências, legal hold e consistência banco/objeto. Direito de remoção afeta dados elegíveis, não evidência sob obrigação legal. Backups possuem expiração e processo de propagação da exclusão.
