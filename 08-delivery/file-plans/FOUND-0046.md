# Plano de arquivos — FOUND-0046

- **Issue:** Definir convenções de logs estruturados
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Padronizar campos, escopo, redaction e níveis. |

## Arquivos por ocorrência

### FOUND-0046@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0046.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0046.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0046.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0046/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/logging.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_log_redaction.py` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 94d61ed255a1

As rows `DELIVERY` originais `/platform/observability/logging.py`, `/config/logging.yaml` e `/tests/observability/test_log_redaction.py` estavam stale: fora de `/contexts/<ctx>/` o `/platform/` só aceita `contracts-kernel/contracts-manifest.json`, `/config/` e `/tests/` top-level não existem como destino do owner, e o domínio e os testes vivem em `/contexts/processing/`. Reconciliadas para `domain/logging.py` e `tests/test_log_redaction.py`. Níveis e formato são expressos em código (`LogLevel`, `Environment`, `LogPolicy`), sem `logging.yaml`: não há consumidor de configuração a materializar. Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono). Nenhum desses caminhos stale pertencia a outra issue, então o registro de colisões não muda.

## Ampliação autorizada — tarefa vmpipe 94d61ed255a1

As quatro matrizes listadas como `PHASE_F_ADMIN` atualizam o `required_artifact` da dependência de FOUND-0047 para os dois arquivos de Processing. A `PHASE_F_ISSUE_REVIEW_MATRIX` também registra a implementação da FOUND-0046 como `DONE`. A `PHASE_F_OCCURRENCE_REVIEW_MATRIX` mantém o status da baseline documental exigido pelo validador da Fase F.

A ampliação também cobre a matriz de planos, as duas projeções de validação, as contagens esperadas em `occurrence_dependencies.py` e o respectivo hash na atestação legada. Owner Processing. AI e Storage são consumidores em escopo de leitura.
