# Plano de arquivos — FOUND-0010

- **Issue:** Criar harness mínimo de arquitetura
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `VALIDATION_OWNER` | YES | Testar boundaries, imports e composição de dependências. |

## Arquivos por ocorrência

### FOUND-0010@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0010.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0010.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0010.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0010/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/architecture/test_boundaries.py` | QA/Architect | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/architecture/test_dependency_direction.py` | QA/Architect | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões do Dono aplicáveis a este plano

Origem: tarefa vmpipe `6ae977a0e086`, parte 1 (issue #17). Esta parte cria o harness em `/tests/architecture/test_boundaries.py` e `/tests/architecture/test_dependency_direction.py` (pytest, marcador `unit`), que exercita o checker FOUND-0002 (`tools/architecture/check_dependencies.py`) em árvores descartáveis (exemplos válidos e inválidos) e na árvore real. Os helpers/fixtures compartilhados ficam em `test_boundaries.py`; não foi criado `conftest.py` para não ampliar a matriz de arquivos. Review independente (Tech Lead + QA) segue pendente.

## Reconciliação da parte 1

- `PHASE_F_FILE_PLAN_MATRIX.csv` (MODIFY_EXISTING, PLATFORM, DOCUMENT_ONLY): as 3 linhas de evidência/testes passam de `PLANNED_NOT_CREATED` para `EXISTS`. Linhas permanecem 2029.
- `final-readiness-validation.json` regenerado (`sync_contract_registry.py` sem `--check`; `validate_final_readiness.py --update`): `repository_files` 1565→1568 (+review.json, +2 testes) e `json_files_checked` 233→234 (+review.json). Nenhuma contagem de testes do 10-audit precisou mudar.
- Riscos/lacunas: o harness reutiliza o checker existente e não cobre contextos reais (há apenas `contexts/ai` com manifesto); sem alvo `make test` (pendente fora desta issue); aprovação humana independente pendente.
- Rollback: `git revert` da mudança (remove `tests/architecture/`, restaura matriz, plano e `final-readiness-validation.json`).
