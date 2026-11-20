# Plano de arquivos — FOUND-0049

- **Issue:** Definir supply-chain gates e SBOM
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** os caminhos e operações abaixo delimitam a entrega da ocorrência.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Fixar scanning, pinning, licença e resposta a CVE. |

## Arquivos por ocorrência

### FOUND-0049@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0049.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0049.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0049.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0049/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/security/generate_sbom.sh` | Security | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/security/license-policy.yaml` | Security/Legal | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/security/README.md` | Security | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/security/supply_chain.py` | Security | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/security/tests/test_supply_chain.py` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/10-audit/evidence/FOUND-0049/A0.4/sbom.cdx.json` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |

## Reconciliação e ampliação autorizadas

- A decisão do Owner na tarefa vmpipe 59d27774227e substitui os caminhos stale:
  `/config/security/license-policy.yaml` por `/platform/security/license-policy.yaml` e
  `/tools/security/generate_sbom.sh` por `/platform/security/generate_sbom.sh`
  (`/config/` e `/tools/security/` não existem).
- O alvo `make supply-chain` substitui `/.github/workflows/supply-chain.yml` nesta entrega:
  gera o SBOM e valida licenças e pinning, saindo com código ≠ 0 em violação. Nada em
  `.github/workflows/` foi criado ou alterado. O workflow de CI fica deferido a uma issue
  própria, que ligará o alvo `make supply-chain`.
- As ampliações `PHASE_F_ADMIN` cobrem o Makefile (compartilhado, de PLATFORM; sua linha administrativa
  mantém a serialização dos itens DELIVERY registrada em FCR-004), a documentação, o gerador
  `supply_chain.py` (usado por `generate_sbom.sh`), a suíte, o SBOM anexado como evidência e os
  registros/derivados de governança. Nenhuma colisão DELIVERY foi acrescentada ou removida.
- Os destinos normativos da dependência consumidora (FOUND-0055) foram reconciliados nas projeções
  das Fases B e F. A matriz de ocorrências preserva o estado da revalidação documental exigido pelo
  validador; o estado de implementação está na issue e na matriz de revisão de issues.
