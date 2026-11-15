# Plano de arquivos — FOUND-0014

- **Issue:** Executar review independente da fundação modular
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED_UNDER_OWNER_WAIVER`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `VALIDATION_OWNER` | YES | Emitir gate PASS/FAIL antes de A0.2 e A0.3. |

## Arquivos por ocorrência

### FOUND-0014@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0014.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0014.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0014.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0014/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md` | Independent Reviewer | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada pelo Owner — tarefa f717f0bbc70c

Precedência issue > file plan > test plan. Writer único: agente vmpipe nesta worktree; preflight proporcional ADR-083/seção 19. Baseline limpa; sem outros writers observados. Review produzida pelo agente sob waiver, mantendo owner documental Independent Reviewer. A matriz F e projeções são reconciliadas nesta mesma parte; não há novo requisito nem contrato específico.

| Operação | Path exato | Owner |
|---|---|---|
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0002.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0003.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0004.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0005.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0006.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0007.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0009.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0010.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0011.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0012.md` | PLATFORM |
| MODIFY_EXISTING | `/08-delivery/issues/FOUND-0013.md` | PLATFORM |
| MODIFY_EXISTING | `/10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv` | PLATFORM |
| MODIFY_EXISTING | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA |
| MODIFY_EXISTING | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM |
| MODIFY_EXISTING | `/10-audit/phase-f-validation.json` | PLATFORM |
| MODIFY_EXISTING | `/10-audit/final-readiness-validation.json` | PLATFORM |

Não modificar FOUND-0001, FOUND-0008, produto ou .github/. Waiver expira em A0_1_EXIT; não equivale a PASS nem promove A0. Solo-review e gates remotos preservados.

A ampliação administrativa é autorizada pela tabela exata acima. Na matriz F são atualizados os dois estados de artefatos criados para EXISTS, sem adicionar linhas administrativas redundantes. Contagens da matriz permanecem 2029 (797 PHASE_F_ADMIN, 955 DELIVERY, 277 EVIDENCE); nenhum ajuste de teste ou validator é necessário.
