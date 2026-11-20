# Plano de arquivos — FOUND-0047

- **Issue:** Definir métricas e traces ponta a ponta
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Propagar IDs de workflow/operação/job/tentativa e tenant. |

## Arquivos por ocorrência

### FOUND-0047@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0047.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0047.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0047.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0047/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/tracing.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/metrics.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_tracing_metrics.py` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/tests/test_phase_f_shared_path_validation.py` | Processing | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe e7232154f23e

As rows `DELIVERY` originais `/platform/observability/tracing.py`, `/platform/observability/metrics.py` e `/config/otel-collector.yaml` estavam stale: `/platform/` só aceita `contracts-kernel/contracts-manifest.json` fora de `/contexts/<ctx>/`, `/config/` não existe como destino do owner, e o domínio e os testes vivem em `/contexts/processing/`. Reconciliadas para `domain/tracing.py`, `domain/metrics.py` e `tests/test_tracing_metrics.py`. A convenção do collector é expressa em código (propagação e rótulos fechados), sem `otel-collector.yaml`: não há consumidor de configuração a materializar. Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono).

Colisão removida: `/platform/observability/metrics.py` era compartilhado com `GEO-2602@2.10` (`FCR-045`, `SEQUENTIAL_REUSE`). Ao sair do plano da FOUND-0047, o caminho passa a ter uma única ocorrência e o registro `FCR-045` foi removido (69 → 68 linhas). O caso de teste que usava esse caminho em `test_phase_f_shared_path_validation.py` passou a usar `/tools/architecture/check_modularity.py` (também `SEQUENTIAL_REUSE`); só o dado mudou, não a lógica. O plano da GEO-2602 permanece intacto.

## Ampliação autorizada — tarefa vmpipe e7232154f23e

As quatro matrizes de dependência/revisão atualizam o `required_artifact` da dependência de FOUND-0055 sobre FOUND-0047 e o status da FOUND-0047 na `PHASE_F_ISSUE_REVIEW_MATRIX` (`DONE`); a `PHASE_F_OCCURRENCE_REVIEW_MATRIX` mantém o status da baseline documental exigido pelo validador. A ampliação cobre também a matriz de planos, o registro de colisões, as duas projeções de validação, as contagens de `occurrence_dependencies.py`, o hash na atestação legada e o teste de caminhos compartilhados do 10-audit. Owner Processing. AI e Storage são consumidores em escopo de leitura.
