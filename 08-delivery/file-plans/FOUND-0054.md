# Plano de arquivos — FOUND-0054

- **Issue:** Criar doctor documental da arquitetura
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `POLICY_OWNER` | YES | Validar links, contagens, IDs, status e checksums. |

## Arquivos por ocorrência

### FOUND-0054@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0054.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0054.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0054.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0054/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/validate_architecture_docs.py` | QA/Architect | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/architecture-doctor.json` | QA | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada pelo Owner — tarefa vmpipe 12471f8048ac

Issue #122 > file plan > test plan. Owner PLATFORM (transversal): só `10-audit/`, `08-delivery/`, `AGENTS.md` e `Makefile`; os contextos consumidores listados em destinos normativos permanecem read-only. Decisão permanente 2 do Owner: além de validar links, contagens, IDs, status e checksums, o doctor ganha o modo de escrita idempotente `--sync` (`make audit-sync`) e o modo `--check` (chamado por `make test`). Não há contrato novo (sem `sync_contract_registry.py`). `.github/workflows` fora de escopo.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/tests/test_validate_architecture_docs.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/AGENTS.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | NO |

`/Makefile` e `/AGENTS.md` são `PHASE_F_ADMIN`/`DOCUMENT_ONLY` (como FOUND-0048/0049/0053) para não criar nova materialização `DELIVERY` nem colisão. As matrizes de dependência B/F, de ocorrência e o registro de colisões não mudam de conteúdo (as linhas normativas FOUND-0054→FOUND-0053 já existiam e o `--sync` as preserva). Nenhuma colisão foi removida.

### Regra de sincronização (`--sync`)

- Fonte: file plans (tabelas por ocorrência, incl. ampliações), issues (`Status de implementação`, `Dependências`) e test plans. Derivados: as cinco matrizes (`PHASE_F_FILE_PLAN_MATRIX`, `PHASE_B_ISSUE_DEPENDENCY_MATRIX`, `PHASE_F_DEPENDENCY_MATRIX`, `PHASE_F_ISSUE_REVIEW_MATRIX`, `PHASE_F_OCCURRENCE_REVIEW_MATRIX`), as contagens esperadas (`occurrence_dependencies.py`, `phase-f-validation.json`), o hash do attestation e `architecture-doctor.json`.
- Mudança de path num file plan: a linha da matriz é substituída no lugar e as linhas do `PHASE_F_FILE_COLLISION_REGISTER.csv` passam ao novo path mantendo os issue ids; linhas de colisão nunca são apagadas.
- Ocorrências com layout/estado legado (A0.1–A0.3) listadas em `legacy_unmanaged_occurrences` no `architecture-doctor.json` são preservadas sem alteração.
- `PHASE_F_OCCURRENCE_REVIEW_MATRIX.implementation_status` permanece `NOT_STARTED` (invariante de `validate_phase_f.py`).
