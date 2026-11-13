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

## 2026-09-04 — Owner: beta C2 e prerequisite do benchmark

Baseline: `1a9477205b3fe3464841e60c3cb0d00510450893`. F-01 adiciona GEO-1403@2.6 → GEO-2702@1.11, NORMATIVE/ISSUE_CLOSURE, native-projectable=YES. GEO-2702@1.11 fornece o runner real mínimo para executar backends comparáveis, persistir outputs e registrar métricas para o relatório no harness de GEO-1403@2.6. Os adapters e o fluxo Replace não fornecem esse runner; não há cobertura transitiva equivalente.

F-02: C2 — NARROW_BETA_ACCEPTANCE em AC-GEO-3002-FR-01 e AC-GEO-3102-FR-01, IDs e occurrences 1.12 preservados. Beta valida o MVP acumulado até 1.11; vetorização, Analysis e analytics avançado são OUT_OF_SCOPE_FOR_BETA_1_12. GEO-3002 valida E2E; GEO-3102 compõe/inicializa integrações reais disponíveis. Nenhuma implementação de Analysis é atribuída ao bootstrap.

Nenhuma capability incluída no escopo funcional declarado do beta pode ser falsamente satisfeita por mock, fake ou fixture em substituição à implementação real. Capabilities futuras fora desse escopo não bloqueiam o beta, não recebem implementação falsa nem PASS e permanecem explicitamente futuras.

Ownership futuro preservado: GEO-0805@2.3 (máscara georreferenciada/GeoJSON), GEO-1901/GEO-1903@2.7 (pipeline de vetorização), GEO-2202@2.8 (Analysis concreta), GEO-2203@2.8 (relatório), GEO-2002/GEO-2004@3.2 e GEO-2101/GEO-2102/GEO-2103@3.3 (evoluções de Analysis). Sem antecipação, enabling slice ou nova dependência beta.

Autorização Owner: 31 paths MODIFY, nenhum CREATE/DELETE; 22 novas linhas administrativas, 2029 totais (797 PHASE_F_ADMIN, 955 DELIVERY, 277 EVIDENCE). A expectativa 2028 foi superada explicitamente. Sem alteração de Sprint Catalog, requirements baseline, producers futuros ou validator Final Readiness.

Pares e modos dos quatro bindings derivados preservados; somente required_capability corrigida: GEO-3004/GEO-3101 → GEO-3002 e GEO-3103/GEO-3104 → GEO-3102. GEO-3002 → GEO-3102 permanece proibida pelo ciclo via GEO-3101.

A aprovação de produto é do Owner. Esta sessão é writer; não constitui review independente nem evidencia execução runtime ou promoção de sprint/produto. Rollback pré-integração: reverter apenas o commit isolado da branch; pós-integração: git revert em branch dedicada e review, preservando evidência histórica.


### Handoff factual da correção documental

- Ambiente: Windows / PowerShell; Python 3.12, flags `-X utf8 -B`; sem runtime/backend/frontend.
- Baseline local/main/origin/main e remota confirmada: `1a9477205b3fe3464841e60c3cb0d00510450893`.
- Branch/worktree: `fix/GEO-3002-beta-dependency-scope-and-benchmark-runner` / `geo_simulation-beta-correction`; writer único Codex; preflight limpo, uma worktree main anterior e nenhuma PR aberta/conflitante.
- Owner técnico: AI (GEO-1403), PLATFORM (GEO-3002/GEO-3102), QA (test plans); responsável pelos 22 paths centrais: raphaelperrut, handle `@raphaelperrut`.
- Scope factual: 31/31 MODIFY, CREATE=0, DELETE=0, unauthorized=0, unplanned=0; nenhum path runtime, contrato, migration, supplemental ou ocorrência criado.
- Source/projection reconciliation: exatamente dois criterion_ids alterados; as 245 occurrences, roles e closure authorities permanecem idênticas à baseline; os quatro bindings mudam somente required_capability.
- Matriz de arquivos: 2007 linhas originais preservadas e 22 PHASE_F_ADMIN acrescentadas, sem mudança em DELIVERY/EVIDENCE; fonte canônica e projeção conferidas por categoria/operação/path/owner/estado/runtime_claim.
- F-01 = RESOLVED_IN_REPOSITORY; F-02 GEO-3002/GEO-3102 = RESOLVED_BY_OWNER_PRODUCT_SCOPE / IMPLEMENTED_DOCUMENTALLY; ambiguity=0.
- Findings abertos desta correção: BLOCKER=0, HIGH=0, MEDIUM=0, LOW=0. A primeira execução F detectou representação inválida de basis/Owner; esses campos foram corrigidos nos paths autorizados e F foi reexecutada com PASS.
- Baseline global preservada: clean=176, F-01=1, F-02=2. FULL_REAUDIT_REQUIRED=NO; DELTA_ONLY_REVIEW_SUFFICIENT=YES. Nenhuma nova auditoria semântica global.
- Nenhuma review independente ou execução funcional é declarada. As issues/occurrences permanecem NOT_STARTED e os testes de produto NOT_EXECUTED. Sem promoção de A0, beta, piloto ou produção.
- Handoff: candidato local para delta review do Owner e sessão de review separada; sem push/PR ou alteração GitHub. Não cria follow-up.
- Rollback: reverter exclusivamente o commit lógico desta branch; após integração, usar git revert em branch dedicada e review, preservando histórico/evidências.
- Cutoff de evidência: antes do commit, sem hash autorreferente; hashes SHA-256 de texto portátil abaixo, excluindo este Decision Log e o relatório que o referencia.

Registro consolidado em UTC: `2026-09-04T07:33:15+00:00`.

| Comando / método efetivamente executado | Exit | Resultado |
|---|---:|---|
| Python `10-audit/tests/test_occurrence_dependencies.py` | 0 | PASS — 30 testes, incluindo casos negativos F-01/F-02 |
| Python `10-audit/validate_phase_b.py`, via runpy com guard da allowlist | 0 | PASS |
| Python `10-audit/validate_phase_f.py`, via runpy com guard da allowlist | 0 | PASS após correção dos campos |
| Python `10-audit/occurrence_dependencies.py` | 0 | PASS — reconstrução integral dos cinco grafos; zero ciclos/producer-later |
| plan_identity + comparação CSV por IDs/bindings com git show da baseline | 0 | PASS — 231/230/1; delta preservado |
| Python `10-audit/validate_final_readiness.py --update`, via runpy com guard | 0 | PASS factual — 2029 linhas |
| Python `10-audit/validate_final_readiness.py --check` | 0 | PASS — atestação corresponde à recomputação |
| `git diff --check` e comparação de allowlist | 0 | PASS — 31/31 paths |

| Path autorizado | Operação | SHA-256 portátil no cutoff |
|---|---|---|
| `08-delivery/issues/GEO-1403.md` | MODIFY | `c01e35965e14e49c1bfa8417bf332dbaeb00df23c8655d5dceff4d5ed6ba1b27` |
| `08-delivery/file-plans/GEO-1403.md` | MODIFY | `e4ecb511ce75b52b8f5f8bdcda6a24aaaae593b2b033015a55f85f9248b2a9c0` |
| `08-delivery/test-plans/GEO-1403.md` | MODIFY | `255a1109d85bae22d4cde27eda994e7b8a474336276a2a3662d3f87ce725c1a1` |
| `08-delivery/issues/GEO-3002.md` | MODIFY | `16fe99fccf722e7dcdf01652eab167463207a2e0c3dd29c83d60d90b7a46c1f6` |
| `08-delivery/file-plans/GEO-3002.md` | MODIFY | `2a15f19843e9b479fc96d9acb2d8a330b650f04d2f14e6ef8ba33ddfdfcbd62c` |
| `08-delivery/test-plans/GEO-3002.md` | MODIFY | `0fcf3609459c3dab5134b1cd7356339f4e5482abb87a531032acb621b0f3a768` |
| `08-delivery/issues/GEO-3102.md` | MODIFY | `ea584b70c13759e3109d678dfebf94a6f0a61334d02339e97fd203e17d61be9b` |
| `08-delivery/file-plans/GEO-3102.md` | MODIFY | `ed6808df2c8ee1c5092b0229d9dbccc27e9b61da54b39d6adf9fe26492c02eb8` |
| `08-delivery/test-plans/GEO-3102.md` | MODIFY | `922b1dd1bde985d24d24e1721fc78d18cc0617bf93d1646ee182d33e8133bbd2` |
| `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | MODIFY | `5cc77abc4894afc46648b33ad064de644285d87958f2d15945a90cf6fd8984bc` |
| `10-audit/PHASE_B_ISSUE_MATRIX.csv` | MODIFY | `b9c374bae7bb3aaadf17f6563f50d4edd8124151d2054366d491b1c07540ba16` |
| `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv` | MODIFY | `5dfa53d96de808c4b734582ecc02ca50028a46489145732edbf796e0a1803a37` |
| `10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | MODIFY | `6fc595a31989b41c2a9cef80e43e0b915d2b77aae432dd9726bfd2e8f156b673` |
| `10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | MODIFY | `a8e25b46620a43a2610d4b97e6f6794e3ed83a6dddc2e1ec82238459dcc440cf` |
| `10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | MODIFY | `da261565d2af93c14afcd39ac03d72e2b33ecc17180145c4981d5f1b8cfc70eb` |
| `10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | MODIFY | `debef097bf8d0f952ea2f67c898329f01774628d7034465a23178a5caf180d24` |
| `10-audit/PHASE_F_TECHNICAL_SURFACE_MATRIX.csv` | MODIFY | `0ee4cd1ea17691aecf036727be42c5d0c7cf7fd80ea40cabbb6590eef4301b81` |
| `10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | MODIFY | `7a81d9f8949927e5c059a230f604fc8c34711873677a54bc001b97726296f8b8` |
| `08-delivery/sprints/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md` | MODIFY | `4f6c15362bec6d7160a2e13ef232f8e329463437b0993091b6d84b9e866f6b64` |
| `10-audit/phase-f-reviews/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md` | MODIFY | `efdfcea780fa21ed363f93816b8e3a0eb5dfebe584f0e0190a5d1c3faef259d0` |
| `10-audit/phase-f-reviews/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md` | MODIFY | `d34dc39c0a1c713a1f84d3d84f1bfe442c7f912df999bac66a53de5bf1334733` |
| `10-audit/occurrence_dependencies.py` | MODIFY | `b4d61b428022f389a1a4c22d2987d92d9b3c97473def3048815c773f5f9be836` |
| `10-audit/tests/test_occurrence_dependencies.py` | MODIFY | `9744ee0efc3a17456f15d46088cf80f53ae7e415ab0e5cb3ab4e1287813cb8d3` |
| `10-audit/validate_phase_b.py` | MODIFY | `c694121571873af540a98d5ec7278d79ed1bb3f752a5c663b0ff55f7a8587488` |
| `10-audit/phase-b-validation.json` | MODIFY | `fd8beb9e09dc06f52cc8eb165ccf4189daef7fbc5fd14e662194a17e58d5d6a7` |
| `10-audit/phase-f-validation.json` | MODIFY | `d38fcbd6b15d70da77f12983f48aab51c4cb413a5b49fa2bba3b95b0a9076687` |
| `10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | MODIFY | `2e6f36e4b9eb2820a859a43dac16e3ab6d974d4e6c18e9f2e8a33e8dfc20f7e9` |
| `manifest.json` | MODIFY | `ce2d0f5f947254101bf62801b0722839839ef4f3bce935d418406c424ca0168a` |
| `10-audit/final-readiness-validation.json` | MODIFY | `911cd60cbbe64219fee347f9c2342b5e505c58e95839723237486bab691c7888` |

## 2026-11-13 — Owner: estado pós-cutover, CI de rotina e rota do A0_1_EXIT

Baseline: `42ecfe91c9161870fc49b51622f8a176b8e1a89a`. Registro factual em `10-audit/PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md`.

- O Project v2 nº 2 já reflete a consolidação ADR-081 (12 macro-sprints em `Delivery Sprint`, 30 épicos funcionais); milestones nativos permanecem na escala legada de 35 sprints e passam a ser histórico.
- Fonte única de cronograma de execução: campo `Delivery Sprint` e view `12 Macro-sprints — Operacional`.
- A execução dos validadores A–G pelo CI em PR/push é checagem de regressão e não constitui a auditoria global A–G/Final Readiness reservada à etapa final.
- A0_1_EXIT seguirá a opção 2 de `09-status/gates/A0_1_SOLO_REVIEW_GOVERNANCE_2026-07-18.md`: aceitação formal de risco do Owner, a ser assinada no gate dentro de FOUND-0014. Esta decisão antecipada não é PASS e não autoriza A0.2, piloto ou produção.
- Views removidas do Project: Backlog, Current iteration, My items, Blocked, Needs Evidence, In Review e Foundation History; snapshot e rollback no registro factual.
- OD-012 decidido: waiver de review solo com garantia reduzida para A0.2–A0.4, aplicável após A0_1_EXIT e expirando no A0_EXIT ([gate](gates/A0_2_TO_A0_4_SOLO_REVIEW_GOVERNANCE_2026-11-13.md)); não é PASS.
- OD-013 decidido: sem plano pago, proteção remota da `main` não será ativada; risco aceito, com integração somente por PR, CI verde e squash merge.
- #312 incluída no Project (SPRINT-001) e view Current Sprint refiltrada por `delivery-sprint:SPRINT-001`.
- CI: pin do runner do `architecture-boundaries` em `ubuntu-24.04` autorizado (PR #315).

Sem alteração de matrizes canônicas, dependências, issues, milestones, CI ou proteção remota. Sessão writer; não constitui review independente.
