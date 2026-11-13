# Decisões abertas e bloqueadores de promoção

**Atualizado em:** 2026-11-13  
**Situação documental:** nenhuma pendência bloqueia o início do A0.1 após autorização explícita do Owner.

## Distinção obrigatória

- **Bloqueador de A0.1:** impede começar a fundação.
- **Decisão de implementação:** deve ser fechada dentro da issue indicada antes de seu merge.
- **Bloqueador de promoção:** não impede A0.1, mas impede A0 Exit, piloto ou produção.

| ID | Tema | Estado | Owner | Prazo/gate | Decisão ou evidência requerida |
|---|---|---|---|---|---|
| OD-001 | Autorização formal do A0 Start | `OPEN_BLOCKER_TO_START` | Product/Architecture Owner | Antes do primeiro commit A0.1 | Registrar `GO` e nomear Tech Lead, QA e reviewers. |
| OD-002 | Versões exatas de Python, Node, uv e pnpm | `OPEN_IN_FOUND-0001_0008` | Platform Owner | Antes dos merges FOUND-0001/0008 | Pins compatíveis e lockfiles reproduzíveis. |
| OD-003 | Checkpoint inicial Qwen e licenças | `DEFERRED_BLOCKER_TO_AI_GATE` | AI Owner + Jurídico | Antes de FOUND-0037/0038 e piloto | Model manifest, licença, hash, benchmark e fallback. |
| OD-004 | Fontes geoespaciais e licenças por tenant/uso | `DEFERRED_BLOCKER_TO_INGESTION_GATE` | Catalog Owner + Jurídico | Antes de ingestão externa/piloto | Registro de fonte, termos, proveniência e política de cache. |
| OD-005 | Capacidade e custo GPU | `NOT_EXECUTED_BLOCKER_TO_PILOT_BUDGET` | AI/SRE/FinOps | Antes de `BUDGET_APPROVAL` e `PILOT_LAUNCH` | Benchmarks p50/p95, throughput, cold start, VRAM e custo por operação. |
| OD-006 | Topologia final do piloto | `DEFERRED_BLOCKER_TO_PILOT_BUILD` | SRE/Architecture | Antes de construir ambiente piloto | Classe `PILOT_SINGLE_HOST`, limites, backup e critérios de parada. |
| OD-007 | Topologia resiliente de produção | `DEFERRED_BLOCKER_TO_PRODUCTION` | SRE/Architecture | Antes de `PRODUCTION` | HA, RPO/RTO, restore testado, capacity plan e SLO. |
| OD-008 | RIPD/LGPD e residência de dados | `NOT_EXECUTED_BLOCKER_TO_PILOT_LAUNCH` | DPO/Jurídico/Security | Antes de usuários reais | Inventário, bases legais, retenção, direitos, operadores e incidentes. |
| OD-009 | Segurança ofensiva e supply chain | `NOT_EXECUTED_BLOCKER_TO_PILOT_LAUNCH` | Security | Antes de piloto | Threat model, SAST/DAST/SCA, SBOM, secrets, SSRF e arquivos hostis. |
| OD-010 | Restore, rollback e migração | `NOT_EXECUTED_BLOCKER_TO_PILOT_LAUNCH` | Data/SRE | Antes de piloto | Restore real, expand/contract, rollback e reconciliação auditável. |
| OD-011 | Modelo de suporte e plantão | `NOT_EXECUTED_BLOCKER_TO_PRODUCTION` | Operations Owner | Antes de produção | RACI, escala, runbooks, incidentes, bus factor e capacidade humana. |
| OD-012 | Modelo de review após A0_1_EXIT | `DECIDED_WAIVER_REDUCED_ASSURANCE` | Owner | Vigente de A0_1_EXIT até A0_EXIT | Decidido em 2026-11-13: [A0_2_TO_A0_4_SOLO_REVIEW_GOVERNANCE_2026-11-13.md](gates/A0_2_TO_A0_4_SOLO_REVIEW_GOVERNANCE_2026-11-13.md). Waiver não é PASS; A0_EXIT exige review independente ou aceitação formal de risco. |
| OD-013 | Proteção remota da `main` | `OPEN_OWNER_ACTION` | Owner | Antes de piloto | API do GitHub (2026-11-13): branch protection em repositório privado exige GitHub Pro (`HTTP 403: Upgrade to GitHub Pro`); ruleset `main-protection` exige conta Team. Opções: assinar GitHub Pro e ativar proteção clássica com checks obrigatórios; ou manter disciplina de PR com risco aceito e documentado. |

## Parecer

Depois de fechar `OD-001`, o time pode iniciar A0.1. Os demais itens devem ser resolvidos no sprint ou gate indicado; não devem ser antecipadamente marcados como executados.
