# Registro factual do estado remoto pós-cutover — 2026-11-13

> Status: REGISTRO FACTUAL + DECISÕES DO OWNER. Não executa auditoria A–G/Final
> Readiness, não altera matrizes canônicas, dependências, issues ou milestones e
> não promove sprint, A0, piloto ou produção.

**Work ID:** ADR-081 (consolidação do roadmap em 12 macro-sprints).
**Baseline `main`:** `42ecfe91c9161870fc49b51622f8a176b8e1a89a`.
**Método:** leitura do GitHub Project v2 nº 2 e das issues pela interface web
autenticada do Owner; leitura e validadores locais do repositório. Sessão de
writer; não constitui review independente.

## 1. Divergência registrada

[A proposta de consolidação](history/02-product/ROADMAP_CONSOLIDATION_PROPOSAL_2026-10.md) e
[a reconciliação de milestones](history/ROADMAP_MILESTONE_RECONCILIATION_2026-10.md) descrevem a consolidação
como proposta, com `NO-GO para cutover`. Em 2026-11-13 o Project remoto já
reflete o modelo consolidado. Este registro documenta o estado observado; a
data, o executor e o snapshot pré-migração do cutover remoto não foram
localizados no repositório e permanecem `NOT_VERIFIED`.

## 2. Estado observado do Project v2 nº 2

| Item | Valor observado |
|---|---|
| Itens no Project | 263 issues (230 canônicas + 31 épicos + #22 bug + #27 follow-up) |
| Status | 12 Done, 250 Backlog, 1 Blocked (#21) |
| Campo `Delivery Sprint` | `SPRINT-001`…`SPRINT-012`; 263/263 itens preenchidos |
| Campo `Functional Epic` | 30 opções |
| Campo `Closure Sprint` | 35 opções legadas (A0.1–A0.4, 0.1–3.5) |
| Campo nativo `Iteration` | 3 iterações encerradas (jul–ago/2026), nenhuma ativa ou futura |
| Épicos no Project | 30 abertos + #48 encerrado |
| Issue aberta fora do Project | #312 (FOUND-0057) |

Contagem de itens por `Delivery Sprint`: 001=71, 002=12, 003=14, 004=18,
005=13, 006=29, 007=37, 008=9, 009=17, 010=16, 011=13, 012=14.

## 3. Milestones nativos

- Os 35 milestones `Sprint 01`…`Sprint 35` permanecem na escala legada, todos
  abertos e sem due date.
- Os milestones 06, 07, 10, 13, 14, 15, 22–25 e 31–34 contêm apenas filhas e
  um épico legado encerrado fora do Project (#53, #54, #57, #60, #61, #62,
  #69–#72, #78–#81).
- Os épicos #302–#311 não têm milestone; os demais 20 épicos abertos herdaram
  milestone legado, que diverge do `Delivery Sprint` (ex.: #49 Sprint 02 /
  SPRINT-001; #59 Sprint 12 / SPRINT-004).
- O "salto" Sprint 12→16 observado era efeito de visualização: a view Backlog
  agrupava por milestone com hierarquia, e as filhas aparecem sob o grupo do
  épico-pai (ex.: #164, milestone Sprint 13, sob #59, milestone Sprint 12).

## 4. Dependências — verificação ao vivo

- 230/230 issues canônicas lidas; **208** vínculos nativos `blocked by`.
- 208/208 vínculos remotos pertencem aos 385 pares de
  `10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`; nenhum vínculo remoto fora da
  matriz.
- Zero ciclos no grafo remoto e no grafo canônico de 385 pares.
- Cadeia A0.1 remota: #16 ← #8; #17 ← #9, #16; #21 ← #8, #9, #10, #17;
  #19 sem blocker.
- Método: eventos de timeline `BlockedByAdded/Removed` por issue. Não substitui
  `DEPENDENCY_RECONCILIATION_PASS`; confirma que o estado remoto permanece
  coerente com ele.

## 5. CI e proteção remota

- `repository-governance.yml` executa validadores determinísticos de
  consistência documental (`validate_phase_a`…`g`,
  `validate_final_readiness.py --check`). Em `main` passam com exit 0; o
  workflow registra 117 execuções, as mais recentes verdes em ~20–25 s.
- Ruleset `main-protection` existe, mas o GitHub informa que não é aplicado em
  repositório privado de conta pessoal. Não há branch protection clássica. CI e
  review não são exigidos remotamente (ver §30 de
  `00-governance/BRANCH_AND_WORKTREE_POLICY.md`).

## 6. Decisões do Owner (2026-11-13)

1. **CI como checagem de rotina:** a execução dos validadores A–G pelo CI em PRs
   e push é checagem de regressão e não constitui a auditoria global A–G/Final
   Readiness reservada para a etapa final. A rota normal de PR fica disponível
   para as entregas da A0.1.
2. **A0_1_EXIT por aceitação formal de risco:** conforme opção 2 de
   `09-status/gates/A0_1_SOLO_REVIEW_GOVERNANCE_2026-07-18.md`. A aceitação será
   assinada no gate, dentro de FOUND-0014, com ausência de review independente,
   garantia reduzida, riscos residuais e proibição de piloto e produção. Esta
   decisão antecipada não é PASS, não satisfaz o gate e não autoriza A0.2.
3. **Fonte única de cronograma:** o campo `Delivery Sprint` e a view
   `12 Macro-sprints — Operacional` passam a ser a referência de execução.
   Milestones nativos ficam como histórico legado, sem renumeração.
4. **Views removidas:** Backlog (11), Current iteration (3), My items (5),
   Blocked (6), Needs Evidence (7), In Review (8) e Foundation History (12).
   Permanecem: 12 Macro-sprints — Operacional (13), Current Sprint (2),
   Roadmap (4) e Dependencies (9). Antes da remoção verificou-se que a view 13
   não tem filtro, usa lista plana e contém os 263 itens, superconjunto da
   Backlog. A label `needs-evidence` e os status permanecem nas issues.

## 7. Snapshot das views removidas

```json
[
  {"number":11,"name":"Backlog","layout":"table_layout","filter":"","groupBy":["Milestone"],"sortBy":[["Parent issue","asc"],["Priority","asc"],["Canonical ID","asc"]],"visibleFields":["Title","Status","Milestone","Parent issue","Sub-issues progress","Priority","Evidence","Gate","Work Type","Canonical ID","Bounded Context","Direct Prerequisites","Blocks","Delivery Sprint","Closure Sprint","Functional Epic"],"hierarchy":true},
  {"number":6,"name":"Blocked","layout":"table_layout","filter":"status:Blocked","groupBy":[],"sortBy":[],"visibleFields":["Title","Canonical ID","Work Type","Status","Milestone","Direct Prerequisites","Blocks","Parent issue"],"hierarchy":true},
  {"number":7,"name":"Needs Evidence","layout":"table_layout","filter":"label:\"needs-evidence\"","groupBy":[],"sortBy":[],"visibleFields":["Title","Assignees","Status","Linked pull requests","Sub-issues progress"],"hierarchy":true},
  {"number":8,"name":"In Review","layout":"table_layout","filter":"status:\"In review\"","groupBy":[],"sortBy":[],"visibleFields":["Title","Assignees","Status","Linked pull requests","Sub-issues progress"],"hierarchy":true},
  {"number":3,"name":"Current iteration","layout":"board_layout","filter":"iteration:@current","groupBy":["Priority"],"sortBy":[],"visibleFields":["Title","Assignees","Status","Linked pull requests","Sub-issues progress"],"hierarchy":true},
  {"number":5,"name":"My items","layout":"table_layout","filter":"assignee:@me","groupBy":[],"sortBy":[],"visibleFields":["Title","Priority","Linked pull requests","Sub-issues progress","Size","Estimate","Iteration"],"hierarchy":true},
  {"number":12,"name":"Foundation History","layout":"table_layout","filter":"\"Work Type\":Foundation","groupBy":["Milestone"],"sortBy":[],"visibleFields":["Title","Status","Milestone","Evidence","Gate","Macro Stage","Work Type","Canonical ID"],"hierarchy":true}
]
```

Rollback: views podem ser recriadas manualmente a partir deste snapshot; a
exclusão não altera itens, campos, status ou labels.

## 8. Pendências

- `OD-012` decidido (waiver A0.2–A0.4 até A0_EXIT); `OD-013` decidido (risco aceito, sem plano pago), ambos em `09-status/OPEN_DECISIONS_AND_BLOCKERS.md`.
- `CI`: `architecture-boundaries` falhava por infraestrutura (`ubuntu-latest` →
  26.04 sem Python 3.12.10); correção autorizada pelo Owner na PR #315.

## 9. Ajustes aplicados após este registro (2026-11-13)

- #312 (FOUND-0057) incluída no Project por decisão do Owner, com
  `Delivery Sprint=SPRINT-001`, `Work Type=Foundation`,
  `Canonical ID=FOUND-0057`, `Status=Backlog`; o Project passa a ter 264
  itens. A decisão do Owner prevalece sobre a restrição "não atribuir GitHub
  Project" do corpo da issue; demais restrições da issue (sprint de fechamento,
  milestone, épico, file plan) permanecem.
- View `Current Sprint` (2): filtro alterado de
  `milestone:"Sprint 01 — Fundação modular, boundaries e governança de código"`
  para `delivery-sprint:SPRINT-001`.
