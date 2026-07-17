# Modularidade e gates automáticos

## Limites de revisão

- arquivo Python de produção: alvo inferior a 400 linhas;
- função/método: alvo inferior a 50 linhas;
- complexidade ciclomática por função: máximo 10;
- rota HTTP e task: adapters finos, sem regra de negócio;
- application service: responsabilidade única e pertencente a um contexto;
- repository: sem regra de negócio;
- adapter de IA: sem UI, storage direto ou HTTP de negócio.

## Gate A — Context boundaries

`import-linter`, análise TypeScript e testes de arquitetura bloqueiam:

- import de domínio/aplicação entre contextos;
- API importando implementação de modelo;
- frontend importando internals de contexto;
- worker chamando rotas HTTP internas;
- acesso direto a tabela/schema de outro contexto;
- aggregate ou evento com mais de um owner;
- pacote genérico compartilhando regra de negócio.

## Gate B — Complexidade

CI verifica complexidade, arquivos grandes, duplicação, imports circulares, dead code, tipagem e cobertura de invariantes.

## Gate C — Contratos e eventos

Mudanças em contratos públicos, OpenAPI, eventos, PromptBundle, Artifact, templates e GridSpec exigem versão, teste de compatibilidade, changelog e aprovação do producer owner.

## Gate D — Dados

Toda migration pertence a um contexto e demonstra upgrade, downgrade quando viável, impacto multi-tenant, índices, backfill e rollback. Cross-schema write e FK física não aprovada são blockers.

## Gate E — IA

Backend exige licença, checkpoint fixo e hash, benchmark, limits, quality profile, feature flag e diagnóstico. AI não assume invariantes de Editing ou Segmentation.

## Gate F — DDD conformance

`10-audit/validate_phase_c.py` e os futuros testes de código verificam cobertura das issues, owners únicos, contexto canônico, ausência de pseudo-contextos tecnológicos e consistência entre matriz, issues, sprints e ADRs.
