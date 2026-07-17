# Fase G — CTO Review — Revalidação v2

- **Produto:** GeoSaaS de edição, simulação e análise geoespacial assistida por IA
- **Data:** 2026-07-16
- **Base revisada:** 1.399 arquivos recebidos; pacote atualizado com 1.414 arquivos; 35 sprints; 229 issues; 80 ADRs; 15 contratos núcleo; Fases A–F em `PASS`
- **Natureza:** revisão documental semelhante a due diligence de investimento técnico
- **Parecer documental:** `GO_WITH_CONDITIONS`
- **A0.1:** `GO` somente mediante autorização do Owner
- **A0_EXIT:** `NOT_EXECUTED`
- **PILOT_LAUNCH:** `NO_GO_CURRENTLY`
- **PRODUCTION:** `NO_GO_CURRENTLY`

## 1. Parecer executivo

A arquitetura permanece coerente e suficientemente detalhada para iniciar a fundação A0. O pacote recebido, entretanto, apresentava uma fragilidade de governança: controles CTO estavam bem descritos, porém não estavam convertidos em unidades executáveis com milestone, sprints/issues, owner, aprovador, evidência, validade e gatilho de reexecução. O validator anterior podia aprovar a fase por presença de documentos e tokens, ainda que nenhuma prova operacional existisse.

A revalidação corrige essa lacuna. Foram criados 22 work packages, um evidence register inicialmente `NOT_EXECUTED`, 17 gates de investimento, 18 riscos executivos, 16 dependências críticas e um validator sem promoção automática. O estado correto é: **desenho aprovado com condições; implementação e evidências ainda não iniciadas**.

## 2. Esclarecimento definitivo sobre os 56 `FOUND-*`

`FOUND-*` significa **foundation issue**, não finding da auditoria. São 56 issues fundacionais organizadas em quatro sprints anteriores ao roadmap funcional:

- A0.1 — FOUND-0001–0014: monorepo, boundaries, ownership e harness;
- A0.2 — FOUND-0015–0028: tenancy, persistência, execução e artifacts;
- A0.3 — FOUND-0029–0042: contratos geo, fontes, prompts, templates e IA;
- A0.4 — FOUND-0043–0056: qualidade, observabilidade, segurança, backup e conformance.

DAG normativo: `A0.1 → (A0.2 || A0.3) → A0.4 → decisão do Owner → Sprint 0.1`. `FOUND-0056` emite A0 Ready for Implementation Planning; não lança um piloto.

## 3. Gates de investimento corrigidos

1. `A0_START`: autoriza A0.1;
2. `A0_EXIT`: após A0.1–A0.4 PASS, permite decidir o início do Sprint 0.1;
3. `PILOT_BUILD_START`: construção do MVP;
4. `PILOT_LAUNCH`: somente após Sprint 1.12 e controles mínimos;
5. `PRODUCTION`: somente após Sprint 3.5 e todos os gates válidos.

A redação anterior “piloto após A0” foi removida porque A0 entrega fundação, não produto utilizável.

## 4. Respostas às perguntas do CTO

### 4.1 Existe gargalo?

Há candidatos: GPU/VRAM/model load, fila, I/O de COG, tiles, consultas PostGIS, object storage, outbox/audit e observabilidade. Não é possível declarar o gargalo dominante antes de benchmark. `GWP-004`, `GWP-019` e `GWP-020` exigem SLIs, saturation triggers, headroom e cenários de carga.

### 4.2 Existe lock?

Locks globais continuam proibidos. A revalidação acrescenta contention/deadlock tests, lock budget de migrations, CAS na publicação, limite de retries de serialização e proibição explícita de transação aguardando rede/storage/broker/GPU (`GWP-003` e `GWP-010`).

### 4.3 Existe dependência escondida?

Sim: versões e dados do GDAL/PROJ, CUDA/PyTorch/drivers, checkpoints/licenças, IdP, broker, object API, DNS/TLS, KMS, fontes remotas, CI/registry e conhecimento de pessoas. O novo registro contém 16 dependências críticas com owner, pin/hash, contrato de saída, fallback e teste (`GWP-002`).

### 4.4 Existe vendor lock-in?

Sim, inclusive em open source. Contratos abertos reduzem, mas não removem lock-in sem rehearsal. A alegação de baixo lock-in permanece bloqueada até export/rebuild/reconcile/rollback de DB, objetos, IdP, modelos, observabilidade e CI (`GWP-017`).

### 4.5 Escala?

API, tiles e workers são horizontalmente separáveis; DB, storage, identidade e observabilidade exigem estratégia stateful. Single-host só é piloto. Produção requer failure domains, redundancy, capacity headroom, degraded mode e game day (`GWP-019`).

### 4.6 Quanto custa?

Ainda é `UNPRICED`. A revalidação ampliou o modelo para cloud versus on-premises, CAPEX anualizado, energia/PUE, spares, suporte, depreciação, egress, observabilidade, operação humana, cenários low/base/high, sensibilidade e break-even. Valores dependem de preços reais e benchmark (`GWP-005`).

### 4.7 GPU?

Ainda `UNBENCHMARKED`. Homologação exige backend+checkpoint+runtime+device class e mede VRAM, throughput, qualidade, cold/warm start, residência simultânea, fragmentação, OOM, precisão/quantização, drivers, energia/térmica, spare capacity e lead time de reposição (`GWP-006`).

### 4.8 Latência?

SLOs só serão críveis com p50/p95/p99 de API, tiles, fila, runtime e publicação, mais burn alerts e error budget. Objetivos atuais são provisórios (`GWP-008`).

### 4.9 Fila?

Além de fairness/retry/quarantine, agora são obrigatórios max depth/age, deadlines, admission control, overload shedding, priority-inversion tests, tenant ruidoso e rebuild após perda do broker (`GWP-007`).

### 4.10 Backup?

Backup sem restore não conta. O gate exige DB/objects/identity/config/keys/audit/tombstones, cópia imutável/off-site ou equivalente, key recovery e simulação de deleção, corrupção e ransomware (`GWP-009`).

### 4.11 Migração?

Expand-contract, N/N-1, lock budget, dry-run, backup, forward-fix e rollback de app/schema/model/config devem ser ensaiados com dados representativos (`GWP-010`).

### 4.12 Auditoria?

O ledger deve comprovar clock confiável, identidade de ator/serviço, append-only/WORM equivalente, segregação, redaction, retenção, query e reconciliação outbox→ledger (`GWP-011`).

### 4.13 Observabilidade?

Além de OTel/dashboards, exige cardinality/volume budget, allowlist de atributos, teste de PII, sampling, retenção, custo, owner e runbook (`GWP-012`).

### 4.14 Segurança?

O gate cobre tenant isolation, supply chain e incidentes, e passa a incluir raster/archive/model malicioso: decompression bombs, path traversal, XML, SSRF, driver allowlist GDAL, sandbox, resource limits e safe serialization. Há SLA de vulnerabilidade e revoke/rotate drill (`GWP-013`).

### 4.15 LGPD?

A baseline foi reconferida em fonte oficial da ANPD. Cada deployment precisa de treatment register, papéis, finalidade/base, retenção, decisão/RIPD, DSAR, incidente, fornecedores e transferências (`GWP-014`). O prazo operacional de comunicação mantém referência a três dias úteis e complementação fundamentada em até vinte dias úteis na Resolução nº 15/2024.

### 4.16 Residência e classificação?

Foram criadas labels de handling internas e registro de localização de banco, objetos, backups, logs, suporte, subprocessadores e chaves. Elas não substituem classificação oficial da organização. Conteúdo `RESTRICTED` bloqueia IA externa/egress não aprovado (`GWP-015`).

### 4.17 Rollback?

Cada drill possui tempo máximo, loss envelope, executor, aprovador e decisão rollback/forward-fix. Evidência expira após mudança material (`GWP-010`).

### 4.18 Versionamento?

SemVer/major, N/N-1, support window, deprecation notice, compatibility corpus e leitura histórica são ligados ao gate (`GWP-016`).

### 4.19 Operação e equipe?

A prontidão passa a incluir RACI, suporte, on-call/escalação, service accounts, break-glass, access review e bus factor mínimo 2 em capacidades críticas (`GWP-018`).

## 5. Achados da segunda revisão

Foram encontrados 18 problemas documentais/governança: 6 blockers e 12 high. Todos foram corrigidos no repositório. Isso **não** significa que os riscos operacionais foram encerrados; os 22 work packages continuam `PLANNED_NOT_STARTED` e as evidências `NOT_EXECUTED`.

Detalhes: `PHASE_G_FINDINGS.csv`.

## 6. Plano de implementação da Fase G

Os controles não criam uma nova série de issues. Eles são work packages transversais que apontam para issues/sprints já aprovados:

- A0: governança, dependency inventory, contratos, segurança/observabilidade e evidência;
- Sprint 1.8–1.12: jobs, piloto real, backup/rollback mínimo e gate de lançamento;
- Sprint 2.9–2.11: quotas, observabilidade, GPU/fila, performance e release candidate;
- Sprint 3.4–3.5: escala, produção resiliente, DR, suporte e exit rehearsal.

A matriz completa está em `PHASE_G_WORK_PACKAGES.csv`.

## 7. Estado dos gates

| Gate | Estado atual |
|---|---|
| Fases A–F documentais | PASS |
| Iniciar A0.1 | GO mediante Owner |
| A0_EXIT | NOT_EXECUTED |
| Iniciar construção do piloto | BLOCKED_UNTIL_A0_PASS |
| Lançar piloto | NO_GO_CURRENTLY |
| Capacidade/GPU/custo | NOT_EXECUTED / UNPRICED |
| Backup/rollback/security/privacy/support | NOT_EXECUTED |
| Produção | NO_GO_CURRENTLY |

## 8. Riscos residuais

Permanecem materiais: custo e throughput desconhecidos, falha single-host, restore/chaves, malicious inputs, cross-tenant, migração, data residency, lock-in, storage growth, staffing e evidência expirada. O heatmap atual está em `PHASE_G_RISK_HEATMAP.csv`.

## 9. Correções aplicadas

- validator v2 sem falso positivo de evidência;
- work packages/evidence register;
- critical dependency register;
- gates A0/pilot/production separados;
- DAG A0 unificado;
- baseline ativa 80 ADRs/15 contratos;
- TCO cloud/on-prem e GPU qualification ampliados;
- queue admission/overload;
- immutable/off-site backup e ransomware/key recovery;
- audit/observability hardened;
- malicious geospatial/model inputs e vuln SLA;
- data classification/residency;
- operating model/support/bus factor;
- evidence validity/rerun triggers.

## 10. Decisão final

| Decisão | Parecer |
|---|---|
| Manter arquitetura e investimento documental | `GO_WITH_CONDITIONS` |
| Iniciar A0.1 | `GO`, com autorização do Owner |
| Declarar A0 concluído | `NO_GO` até execução |
| Construir MVP | `NO_GO` até A0_EXIT |
| Lançar piloto | `NO_GO_CURRENTLY` |
| Comprar capacidade de produção | `NO_GO` até benchmark/TCO |
| Declarar SLO 99,5% | `NO_GO` até topologia/game day |
| Processar dados pessoais/restritos | `NO_GO` até gates de privacy/security/residency |
| Declarar baixo lock-in | `NO_GO` até exit rehearsal |
| Lançamento produtivo | `NO_GO CURRENTLY` |

## 11. Artefatos normativos

- `06-quality/CTO_REVIEW_STANDARD.md`;
- `06-quality/PHASE_G_EVIDENCE_AND_PROMOTION_STANDARD.md`;
- `06-quality/OPERATING_MODEL_AND_SUPPORT_STANDARD.md`;
- `PHASE_G_FINDINGS.csv`;
- `PHASE_G_CONTROL_MATRIX.csv`;
- `PHASE_G_WORK_PACKAGES.csv`;
- `PHASE_G_EVIDENCE_REGISTER.csv`;
- `PHASE_G_CRITICAL_DEPENDENCY_REGISTER.csv`;
- `PHASE_G_RISK_HEATMAP.csv`;
- `PHASE_G_INVESTMENT_GATE_MATRIX.csv`;
- `validate_phase_g.py` e `phase-g-validation.json`.

## 12. Fontes LGPD reconferidas

- ANPD — Comunicação de Incidente de Segurança;
- ANPD — Regulamentações da ANPD;
- ANPD — Relatório de Impacto à Proteção de Dados Pessoais (RIPD).

Este relatório não é parecer jurídico e não declara conformidade de deployment.
