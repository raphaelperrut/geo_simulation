# Decision log

## 2026-07-16 — Fase G CTO Review

- `CTO_REVIEW: COMPLETE / GO_WITH_CONDITIONS`;
- `PRODUCTION_READINESS: NO_GO_UNTIL_EVIDENCE_GATES`;
- ADR-077–080 aceitos;
- single-host limitado a piloto; produção exige classe resiliente e game day;
- TCO/custo unitário permanecem desconhecidos até benchmark e preços reais;
- LGPD passa a exigir evidência por deployment, sem declaração genérica de conformidade.

## 2026-07-15 — Revalidação da Fase E v2

- `SPECIFICATIONS: COMPLETE / REVALIDATED / APPROVED`;
- criado wire schema para dez mensagens do AIBackend: request/response de `supports`, `estimate`, `execute`, `validate` e `publish`;
- adicionada cobertura positiva e negativa para os oito Artifact profiles;
- schemas passaram a impor assinatura requerida, gates mínimos de lifecycle e validação antes de `AVAILABLE`;
- PromptBundle passou a verificar covered fields, hashes reais JSON/YAML e golden vector de canonicalização;
- validator passou a usar `FormatChecker`, rejeitar chaves YAML duplicadas e executar negative mutations semânticas;
- 8/8 achados da revalidação resolvidos; implementação funcional permanece bloqueada até A0 PASS.

## 2026-07-15 — Fase E Especificações

- `SPECIFICATIONS: COMPLETE / REVALIDATED / APPROVED`;
- PromptBundle, Edit Case Registry, AIBackend, Template Lifecycle e Artifact Contract promovidos a v2;
- Template Contract criado em v1;
- AIBackend fixa exatamente `supports()`, `estimate()`, `execute()`, `validate()` e `publish()`;
- JSON é forma canônica do PromptBundle e YAML é somente autoria segura;
- Artifact Contract discrimina COG, GeoTIFF, Mask, Vector, Audit, Report, Thumbnail e Preview;
- aprovação é documental e não altera bloqueio de implementação A0.

## 2026-07-15 — Revalidação da Fase D v2

- `ADR_DEFINITIVE: COMPLETE / REVALIDATED / APPROVED`;
- o pacote inicialmente aprovado não era definitivo: 41 ADRs antigos não cumpriam o template declarado e havia quatro ciclos em `Depende de`;
- ADR-001–041 foram normalizados sem renumeração ou mudança silenciosa da semântica;
- ciclos foram eliminados e o grafo de precedência ficou acíclico;
- ADR-073–076 fecharam quatro decisões materiais ainda implícitas;
- série vigente ADR-001–076: 75 Accepted e ADR-013 Superseded by ADR-041;
- implementação funcional continua bloqueada até A0.1–A0.4 PASS.

## 2026-07-15 — Primeira execução da Fase D (snapshot histórico)

> Este registro foi substituído pela revalidação v2 acima.

- `ADR_DEFINITIVE: COMPLETE / APPROVED` na avaliação inicial;
- IDs históricos preservados; série contínua ADR-001–072;
- 31 lacunas resolvidas por ADRs 042–072;
- 71 Accepted e ADR-013 Superseded by ADR-041;
- matrizes das Fases B/C permanecem snapshots históricos;
- implementação funcional continua bloqueada até A0.1–A0.4 PASS.

## 2026-07-15 — Revalidação Requirements Review v2

- os 12 escopos truncados foram completados por emenda normativa sem alterar a fonte histórica;
- critérios agregados passam a ser gates rastreados, e requisitos atômicos/oráculos ficam na matriz de aceite;
- ciclos são verificados no DAG de sprints e no grafo explícito de issues;
- `MUST-PROD` é prioridade canônica para Sprint 3.5;
- A0.2 e A0.3 podem paralelizar após A0.1; A0.4 depende de ambos;
- A0 define contratos/conformance e issues GEO implementam capacidades, evitando duplicidade cross-phase;
- parecer permanece aprovado após 19/19 achados resolvidos documentalmente.

## 2026-07-15 — Requirements Review

- `REQUIREMENTS_REVIEW: COMPLETE / APPROVED`;
- 12/12 blockers resolved documentally;
- no dependency cycles and no logically impossible requirement;
- job lifecycle, Google policy, role taxonomy and overlaps normalized;
- quantitative NFR baseline approved;
- next stage A0.1; product implementation remains blocked until A0 PASS.

## 2026-07-15 — Architecture Review

- `ARCHITECTURE_REVIEW: COMPLETE`.
- `ARCHITECTURE_STATUS: APPROVED`.
- registro histórico: naquela baseline, 40 ADRs e 14 contratos núcleo estavam aprovados; a baseline vigente é 80 ADRs/15 contratos.
- etapa A0 (A0.1–A0.4) e 56 issues fundacionais criadas.
- multi-tenancy, UoW/outbox, modelo de execução, Artifact Contract, Remote Source Gateway, prompt/templates/AI contracts, quality, observability e security são bloqueantes.
- `NEXT_PHASE: REQUIREMENTS_REVIEW`.
- implementação funcional permanece bloqueada.

## 2026-07-11

- stack tecnológica congelada e ADRs 001–010 aceitos;
- código ainda inexistente.

## Revalidação Fase G v2 — 2026-07-16

- decisão documental permanece `GO_WITH_CONDITIONS`;
- A0 PASS não autoriza piloto;
- piloto só pode ser lançado após Sprint 1.12 e `PILOT_LAUNCH PASS`;
- produção permanece `NO_GO_CURRENTLY` até todos os work packages aplicáveis estarem `PASS` e válidos;
- evidência planejada não é evidência executada.
