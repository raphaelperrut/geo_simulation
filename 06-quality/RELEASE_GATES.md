# Release gates

## Gate 0 — Requirements

`PASS` em 2026-07-15: Fase B completa, requisitos rastreáveis, DAG acíclico e critérios quantitativos aprovados.

## Gate A0 — Architecture conformance

A0.1–A0.4 PASS; 83 ADRs vigentes (82 Accepted, 1 Superseded), 16 contratos arquiteturais núcleo e schemas sem órfãos; boundaries, tenancy, ProviderPolicy, artifacts, jobs, templates, planning semântico e provenance sintética de export verificados.

## Gate A — Dependências

Import-linter, Ruff, análise TypeScript e testes de arquitetura bloqueiam dependências proibidas, ciclos e acesso cross-context.

## Gate B — Complexidade

CI verifica complexidade ciclomática ≤10, arquivos excepcionalmente grandes, funções >50 linhas, duplicação, dead code, tipagem e cobertura crítica.

## Gate C — Contratos

OpenAPI, eventos, PromptBundle, Artifact, templates e auditoria exigem versionamento, teste de compatibilidade, changelog e aprovação arquitetural.

## Gate D — Dados

Migration demonstra upgrade, downgrade quando viável, scoping multi-tenant, índices, backfill, estratégia para tabelas grandes e rollback operacional.

## Gate E — IA

Licença, ModelManifest/checkpoint_hash, benchmark, limites, quality profile, fallback, feature flag e diagnóstico são obrigatórios.

## Gate de fonte

ProviderPolicy versionada e executável; attestation não supera DENY; RemoteSourceGateway/SSRF testado.

## Gate de build e segurança

Lint, typecheck, unit, integration, contract tests, secret scanning, dependency scanning, SBOM e doctor.

## Gate de release

Sem mocks no fluxo principal; regressão dentro dos limites; artifacts/lineage/audit completos; observabilidade; restore e rollback demonstrados; aprovação independente.

## Gate G — CTO / investimento

Aplicar a sequência `A0_EXIT → PILOT_BUILD_START → PILOT_LAUNCH → PRODUCTION`. A0 PASS não autoriza piloto. Antes do piloto: Sprint 1.12, limites explícitos e work packages mínimos. Antes de produção: benchmark, TCO, `PRODUCTION_RESILIENT`, filas, restore/ransomware/key recovery, migration/rollback, SLI/error budget, audit, security/privacy/residency, operating model e exit rehearsal. Enquanto qualquer evidência aplicável estiver `UNPRICED`, `UNBENCHMARKED`, `NOT_EXECUTED`, `FAIL` ou `EXPIRED`, o gate correspondente permanece `NO_GO`.
