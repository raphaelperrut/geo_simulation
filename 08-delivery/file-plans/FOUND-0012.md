# Plano de arquivos — FOUND-0012

- **Issue:** Criar templates de handoff e rollback fundacional
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Exigir evidências, comandos, riscos e retorno em toda entrega. |

## Arquivos por ocorrência

### FOUND-0012@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0012.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0012.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0012.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0012/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/07-templates/HANDOFF.md` | Tech Lead | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/07-templates/ROLLBACK.md` | SRE/QA | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões do Dono aplicáveis a este plano

Origem: tarefa vmpipe `f94112e83df2`, parte 1. Ampliação autorizada do path set (fora da lista acima, não presente em `PHASE_F_FILE_PLAN_MATRIX.csv`):

- `/Makefile` (PLATFORM): novo alvo `make test` que roda exatamente as suítes do CI, sem pytest e sem dependência nova: `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python python -m unittest discover -s tools/architecture/tests -p 'test_*.py'` e `... -s tools/roadmap_cutover -p 'test_*.py'`. `pyproject.toml`, `uv.lock` e `.github/workflows` não foram alterados. Alvos `lint`, `typecheck` e `doctor` já existiam e foram confirmados.
- `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` (MODIFY_EXISTING) e `/10-audit/final-readiness-validation.json` (regenerado): reconciliação abaixo.
- GATE-06: este plano não exige arquivos por gate em `gates/`; estado `PARTIAL` (comandos, hashes e correlation registrados em `review.json`; arquivos por gate não gerados). Mesmo status na issue, no test plan e no `review.json`.

## Reconciliação da parte 1

- `PHASE_F_FILE_PLAN_MATRIX.csv`: 2 linhas (`review.json`, `ROLLBACK.md`) de `PLANNED_NOT_CREATED` para `EXISTS`. Linhas permanecem 2029.
- `final-readiness-validation.json` regenerado (`sync_contract_registry.py` sem `--check`; `validate_final_readiness.py --update`); contagens alteradas descritas no `review.json`.
- Riscos/lacunas: templates não são validados automaticamente; aprovação independente (Tech Lead + QA + SRE/Operations) pendente.
- Rollback: `git revert` da mudança (remove `ROLLBACK.md` e `review.json`, restaura templates, Makefile, matriz e planos).
