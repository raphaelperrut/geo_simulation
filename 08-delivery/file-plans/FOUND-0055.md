# Plano de arquivos — FOUND-0055

- **Issue:** Executar Architecture Conformance Review
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `VALIDATION_OWNER` | YES | Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |

## Arquivos por ocorrência

### FOUND-0055@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0055.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0055.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0055.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md` | QA | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/.github/workflows/architecture-boundaries.yml` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/tests/test_api_first_openapi.py` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/tests/test_gis_client_boundary.py` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/architecture-doctor.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 7be656f02ea2

Os 2 DELIVERY stale `/tests/geo|ai/test_found_0055_executar_architecture_conformance_review.py` colapsam na review única `/10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md` (precedente FOUND-0042); nenhum teste foi criado; o `required_artifact` stale de FOUND-0056<-FOUND-0055 (2 caminhos `/tests/geo|ai/...`) foi substituído pela review nas 4 matrizes de dependência/revisão (precedente FOUND-0042); `sync_contract_registry.py` não foi executado. Evidência única em `review.json` (sem arquivos por gate).

## Ampliação autorizada — tarefa vmpipe 7be656f02ea2

Por comentário e decisão do Owner (critérios da issue prevalecem sobre o file plan): `/.github/workflows/architecture-boundaries.yml` recebe 3 steps ADICIONAIS no fim do job `validate` (`make test`, `make security-baseline`, `make supply-chain`), somente inserções (10 linhas), sem remover nem relaxar steps existentes, sem `continue-on-error`, sem action nova, `permissions: contents: read`. `make test` já cobre tools/architecture/tests, tools/roadmap_cutover, platform/security/tests, platform/contracts-kernel/tests, 10-audit/tests e `validate_architecture_docs.py --check`. Run do CI do PR: `PENDING_CI_RUN`.

## Correção revelada pelo novo gate — tarefa vmpipe 7be656f02ea2

`platform/contracts-kernel/tests/test_api_first_openapi.py` e `test_gis_client_boundary.py` foram convertidos para unittest puro (sem `import pytest`, mesmas verificações): o alvo `make test` usa `unittest discover` e o CI (`uv run --no-sync`) não tem pytest. Workflow e dependências de pytest no CI não alterados. (Consequência: o marker `contract_api` deixa de existir nesses arquivos.) Matrizes do 10-audit regeneradas por `make audit-sync` e `validate_final_readiness.py --update` (não editadas à mão).
