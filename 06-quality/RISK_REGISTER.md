# Registro de riscos — Fase B

| ID | Risco | P | I | Owner | Residual alvo | Controles obrigatórios |
|---|---|---|---|---|---|---|
| R01 | Uso indevido de imagens de terceiros | Alta | Crítico | Product Owner + Legal/Security | Médio | ProviderPolicy; Google view-only; export gate; auditoria |
| R02 | Reforma tardia para multi-tenancy | Alta | Crítico | Architecture/Data Owner | Baixo | tenant desde primeira migration; testes cross-tenant |
| R03 | Serviços/arquivos monolíticos | Alta | Alto | Tech Lead | Baixo | boundaries; import-linter; 400/50/CC≤10 |
| R04 | Duplicação geoespacial | Média | Alto | Geo Platform Owner | Médio | ownership; tipos canônicos; adapters |
| R05 | Pipeline de IA circular | Média | Alto | AI Orchestration Owner | Baixo | ExecutionPlan DAG; router determinístico; gate sem router |
| R06 | Explosão de storage | Alta | Alto | Platform/Storage Owner | Médio | Artifact Registry; quotas; TTL; GC; COG |
| R07 | Saturação GPU | Alta | Alto | ML Platform Owner | Médio | filas; pixel/VRAM budget; backpressure; timeout; quota |
| R08 | Saída semanticamente ruim | Alta | Alto | Product + QA/Benchmark Owner | Médio | preview; revisão humana; benchmark; rejeição; rótulo sintético |
| R09 | SSRF/exfiltração | Média | Crítico | Security Owner | Baixo | gateway; egress; bloqueio de rede interna; limites |
| R10 | Auditoria com dados sensíveis | Média | Alto | Security/Compliance Owner | Baixo | redaction; allowlist; acesso e retenção próprios |

Nenhum risco crítico pode ser aceito por issue isolada. Exceção exige Owner, prazo, mitigação e registro de decisão.

| R11 | SLO de produção sobre single-host | Alta | Crítico | CTO + SRE | Baixo | classes de deploy; produção resiliente; game day |
| R12 | Custo GPU/storage sem limite | Alta | Alto | Owner + FinOps | Médio | TCO; unit economics; budget alerts; quotas |
| R13 | Vendor/runtime lock-in | Média | Alto | Architecture Owner | Médio | contratos; formatos abertos; exit rehearsal |
| R14 | Starvation/retry loop de fila | Média | Alto | Processing + SRE | Baixo | fairness; aging; retry budget; quarentena; reconciliação |
| R15 | Restore inconsistente banco×objetos | Média | Crítico | Storage + SRE | Baixo | restore integrado; manifests; tombstone replay |
| R16 | Migração incompatível/lock prolongado | Média | Crítico | Data + DevOps | Baixo | expand-contract; rehearsal; forward-fix; timeout |
| R17 | Incidente LGPD fora do prazo | Média | Crítico | Controller + Security/Legal | Baixo | clock; playbook; tabletop; evidência |
| R18 | Dependência de pessoa/credencial | Média | Alto | Tech Lead | Médio | owner; runbook; rotação; service accounts |
| R19 | Observabilidade de alta cardinalidade/custo | Média | Médio | SRE | Baixo | allowlist; sampling; retention; cost budget |
| R20 | Declaração prematura de prontidão | Alta | Alto | Owner + CTO | Baixo | investment gates; status explícito; validator |
