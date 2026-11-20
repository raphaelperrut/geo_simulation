# Plano de arquivos — FOUND-0048

- **Issue:** Definir baseline de segurança e segredos
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** os caminhos e operações abaixo delimitam a entrega da ocorrência.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Especificar secret management, mínimos privilégios e hardening. |

## Arquivos por ocorrência

### FOUND-0048@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0048.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0048.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0048.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0048/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/security/baseline.yaml` | Security | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/security/check_secrets.py` | Security | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/security/README.md` | Security | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/security/tests/test_check_secrets.py` | QA | `EXISTS` | DOCUMENT_ONLY |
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

- A decisão do Owner na tarefa vmpipe 495115cf6f45 substitui `/config/security/baseline.yaml`
  por `/platform/security/baseline.yaml` e `/tools/security/check_secrets.py` por
  `/platform/security/check_secrets.py`.
- O alvo `make security-baseline` substitui `/.github/workflows/security-baseline.yml` nesta entrega.
  A ligação do alvo ao CI fica deferida a uma issue própria de CI.
- As ampliações `PHASE_F_ADMIN` cobrem o Makefile e seus seletores, a documentação
  de operação, a suíte do scanner e os registros/derivados de governança. O
  Makefile é compartilhado e pertence a PLATFORM. Sua linha administrativa
  mantém a serialização dos itens DELIVERY registrada em FCR-004. Nenhuma
  colisão DELIVERY foi acrescentada ou removida.
- Os destinos normativos da dependência consumidora foram reconciliados nas
  projeções das Fases B e F. A matriz de ocorrências preserva o estado da
  revalidação documental exigido pelo validador. O estado de implementação
  está na issue e na matriz de revisão de issues.
