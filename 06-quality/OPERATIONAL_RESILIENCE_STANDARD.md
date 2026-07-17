# Padrão de resiliência operacional, filas, observabilidade e rollback

- **Status:** `APPROVED AS PRE-IMPLEMENTATION CONTROL`
- **Data:** 2026-07-16
- **ADRs:** ADR-039, ADR-055, ADR-057, ADR-060, ADR-064, ADR-079

## 1. Classes de implantação

| Classe | Uso | Características | Parecer máximo |
|---|---|---|---|
| `LOCAL` | desenvolvimento | estado descartável; sem dados reais | DEV |
| `PILOT_SINGLE_HOST` | piloto controlado | Compose endurecido; backup externo; sem HA | GO_PILOT |
| `PRODUCTION_RESILIENT` | produção | failure domains separados, redundância do control plane, dados duráveis e restore testado | GO_PRODUCTION |
| `RESTRICTED` | dados/policies restritos | controles de produção + classificação, KMS, auditoria e acesso reforçados | GO_PRODUCTION condicionado |

O SLO de produção de 99,5% não pode ser atribuído a `PILOT_SINGLE_HOST`. A topologia resiliente pode usar Kubernetes ou solução equivalente; a decisão é orientada por evidência, não por preferência de ferramenta.

## 2. Filas

- Redis/Celery não são source of truth; Postgres mantém intenção, estado, lease, attempts e outputs oficiais.
- Filas mínimas: `interactive_cpu`, `interactive_gpu`, `batch_gpu`, `export`, `analysis`, `maintenance`.
- Fairness é por organização/projeto com quota, aging controlado e prioridade explícita.
- Mensagem venenosa encerra o retry budget, grava erro tipado e segue para quarentena/reconciliação; loop infinito é proibido.
- Dispatch e state transition são reconciliados; job autoritativo sem mensagem pode ser reenfileirado idempotentemente.
- Broker loss não pode causar perda de workflow, cobrança duplicada ou promoção duplicada.

Objetivos internos provisórios, a calibrar por benchmark:

| SLI | Piloto | Produção |
|---|---:|---:|
| dispatch p95 após reserva | ≤30 s | ≤10 s |
| idade p95 fila interativa | ≤10 min | ≤5 min |
| jobs sem progresso detectados | ≤2 min | ≤1 min |
| reconciliação de dispatch | ≤5 min | ≤2 min |
| mensagens em quarentena sem owner | 0 | 0 |

## 3. Locks e concorrência

- nenhuma transação aguarda rede, storage, broker ou GPU;
- optimistic concurrency é padrão; lock pessimista exige escopo, timeout e teste de contenção;
- migration lock tem janela, observabilidade e kill/rollback plan;
- model load usa lock local por hash com timeout, sem lock global de plataforma;
- publish usa compare-and-set para um único output oficial;
- deadlock/serialization retry é limitado e não duplica efeitos externos.

## 4. SLI/SLO e error budget

Cada serviço define disponibilidade, latência, erro, saturação e freshness. O error budget mensal é `1 - SLO`. Quando 50% do budget é consumido em 7 dias ou 100% em 30 dias, releases de risco são congelados até estabilização, salvo correção de segurança/continuidade.

Alertas precisam de owner, severidade, ação, link de runbook e condição de resolução. Métrica sem ação operacional não é alerta.

## 5. Backup e disaster recovery

Conjuntos mínimos:

- PostgreSQL/PostGIS com PITR;
- object storage e versionamento/replicação aplicável;
- Keycloak/identidade, configurações e realm export;
- secrets/KMS metadata e procedimento de recuperação de chaves;
- manifests, policies, schemas, templates e model registry;
- deletion ledger/tombstones e legal holds;
- audit ledger e evidências referenciadas.

Restore integrado segue ordem: identidade/configuração → banco → objetos → chaves → registries → filas reconstruídas → caches descartados → replay de outbox/tombstones → reconciliação → smoke/read-only → liberação escrita.

RPO/RTO de produção permanecem ≤1 h/≤4 h. Evidência trimestral e antes de promoção de infraestrutura é obrigatória.

## 6. Migração e rollback

- schema usa expand/migrate/contract;
- app N e N-1 coexistem durante a janela definida;
- escrita incompatível exige dual-read/write ou cutover explícito;
- migration destrutiva só após prova de ausência de consumidores e backup restaurável;
- rollback de app não assume downgrade destrutivo do banco;
- contratos/eventos/modelos preservam leitura histórica;
- rollback de modelo restaura manifest/checkpoint/quality profile anterior;
- feature flags têm owner, TTL e caminho de remoção.

## 7. Runbooks mínimos

1. API/control plane indisponível;
2. fila crescente ou worker travado;
3. GPU OOM/device failure;
4. Postgres indisponível/replica lag;
5. object storage indisponível/corrompido;
6. outbox/audit projector atrasado;
7. restore completo;
8. migration bloqueada ou incompatível;
9. rollback de release/modelo/configuração;
10. incidente de segurança/privacidade.

## 8. Prova de prontidão

Produção exige game day com falha de API, worker, broker, banco e storage; restore; rollback; replay; e comprovação de que nenhum tenant recebe dados de outro durante degradação.

<!-- PHASE_G_V2_RESILIENCE_START -->
## 9. Admission control e overload — revalidação v2

Cada fila possui max depth/age, deadline, custo/pixel/VRAM budget e política de shedding. Job expirado não inicia silenciosamente; recebe estado/erro tipado. Testes cobrem prioridade inversa, tenant ruidoso, burst, overload sustentado, broker restart e reconciliação. Capacidade indisponível retorna `429/503` ou estado assíncrono equivalente com retry guidance, sem aceitar trabalho ilimitado.

## 10. Backup independente e corrupção

Produção mantém ao menos uma cópia off-site e imutável ou controle equivalente fora do mesmo domínio administrativo. O game day inclui credencial comprometida, deleção maliciosa, corrupção silenciosa, ransomware, perda do KMS/secret manager e recuperação/re-key de chaves. A evidência registra data point restaurado, hashes/contagens, RPO/RTO e divergências.

## 11. Rollback mensurável

Cada release define tempo máximo, loss envelope, responsável e decisão abort/forward-fix. O drill cobre app, schema, model/checkpoint, feature flags, configuração, infraestrutura e clients N/N-1. Migração que excede lock budget ou não possui saída segura é bloqueada.

## 12. Auditoria e observabilidade operacional

Audit timestamps usam fonte de tempo monitorada; acesso administrativo é segregado; retenção e proteção contra alteração são testadas. Telemetria possui orçamento de cardinalidade/volume, allowlist de atributos, teste de conteúdo pessoal, sampling e custo mensal. Alertas sem owner/runbook/action não promovem o gate.
<!-- PHASE_G_V2_RESILIENCE_END -->
