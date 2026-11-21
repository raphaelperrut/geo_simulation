# Decisão de gate — A0_EXIT (A0 Ready for Implementation Planning)

- **Data:** `2026-11-21`
- **Decisor:** `Owner (PLATFORM), desenvolvedor solo — ADR-084`
- **Decisão:** `GO_WITH_CONDITIONS`
- **Escopo:** `A0_EXIT`
- **Baseline/commit:** `362885d`
- **Validade:** `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`

Modo: documento produzido pelo agente (tarefa vmpipe 66307bf48876) sob rota de aceitação formal de risco pelo Owner prevista em `09-status/gates/A0_2_TO_A0_4_SOLO_REVIEW_GOVERNANCE_2026-11-13.md` (opção 2 de "Sprint exit constraint"). Não é GO limpo: os gates A0.1–A0.4 foram emitidos como `PASS_WITH_LIMITATIONS` (GATE-05 renunciado). Este gate permite somente que o Owner decida se o Sprint 0.1 pode iniciar; **não autoriza lançamento do piloto nem produção**.

## Evidências avaliadas

| Evidência | Caminho/hash | Estado | Validade |
|---|---|---|---|
| Issues FOUND-0001..FOUND-0055 | `08-delivery/issues/FOUND-*.md` (status DONE) | `PASS_WITH_LIMITATIONS` | até revogação do waiver |
| Gate A0.4 — conformance (FOUND-0055) | `10-audit/evidence/FOUND-0055/A0.4/review.json`; `10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md` | `PASS_WITH_LIMITATIONS` | até revogação do waiver |
| Emissão do A0_EXIT (FOUND-0056) | `10-audit/evidence/FOUND-0056/A0.4/review.json` | `PASS_WITH_LIMITATIONS` | até revogação do waiver |
| Fases A–G documentais | `10-audit/validate_phase_[a-g].py`, `validate_final_readiness.py --check` | `PASS` | por commit |
| Governança solo A0.2–A0.4 | `09-status/gates/A0_2_TO_A0_4_SOLO_REVIEW_GOVERNANCE_2026-11-13.md`; ADR-084 | `WAIVED_BY_OWNER_SOLO_DEV` | `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER` |
| Qualidade (`make lint`, `typecheck`, `test`, `doctor`) | `10-audit/evidence/FOUND-0056/A0.4/review.json` (`commands[]`) | `PASS` | por commit |

## Condições e riscos aceitos

- Ausência de revisão humana independente: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (nunca PASS). Controles substitutos: revisão cruzada por IA de fornecedor diferente do autor, pipeline checks, aprovação explícita do Owner, lint/typecheck/test/doctor.
- Garantia reduzida: defeitos de design/segurança que um segundo humano detectaria podem passar; fator de ônibus igual a um; pontos cegos compartilhados entre autor e revisor assistido por IA.
- Riscos residuais: conformance estrutural/por leitura, sem DB real nem API; Geo/IA somente `TEST_ONLY`; run de CI do PR comprovado após a publicação.
- Condição (Owner, na revogação do waiver ou na chegada de um segundo revisor): reexecutar a revisão consolidada com revisor humano independente qualificado.
- Rollback: revogar por decisão registrada do Owner; evidências permanecem.

## Itens que permanecem bloqueados

- Lançamento do piloto (`PILOT_LAUNCH`): exige Sprint 1.12 e work packages de `PHASE_G_WORK_PACKAGES.csv` com evidência válida.
- Produção (`PRODUCTION`): exige Sprint 3.5, todos os gates aplicáveis `PASS` e aprovação executiva.
- Registros de Fase G (`manifest.json` com `a0_exit=NOT_EXECUTED`, matriz de investimento) não são alterados por esta decisão.

## Aprovações

- Owner: `GO_WITH_CONDITIONS` — aceitação formal de risco (pendente de confirmação explícita do Owner na publicação)
- Reviewer independente: `WAIVED_BY_OWNER_SOLO_DEV` (expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`)
- Security/DPO/SRE/FinOps: `N/A` — sem superfície de runtime
