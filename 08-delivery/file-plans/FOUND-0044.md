# Plano de arquivos — FOUND-0044

- **Issue:** Definir taxonomia de erros
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Criar códigos estáveis, retryability e safe messages. |

## Arquivos por ocorrência

### FOUND-0044@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0044.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0044.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0044.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0044/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0044_definir_taxonomia_de_erros_persistence.json` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/error_taxonomy.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_error_taxonomy.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/valid/found-0044.json` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/invalid/found-0044.json` | API Contract Owner | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0044_definir_taxonomia_de_erros_persistence.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe e6f48c4032ba

A row `DELIVERY` original `/platform/contracts-kernel/api/found_0044_definir_taxonomia_de_erros.yaml` estava stale: o diretório `api` não existe e fora de `/contexts/<ctx>/` o `/platform/` só aceita `contracts-kernel/contracts-manifest.json`. Reconciliada para `/contexts/processing/contracts-public/found_0044_definir_taxonomia_de_erros_persistence.json`, destino normativo da issue (`/contexts/processing/contracts-public`). Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono).

## Ampliação autorizada — tarefa vmpipe e6f48c4032ba

Owner Processing, writer único Codex/vmpipe. Taxonomia definida uma única vez no contrato (não existe `errors.schema.json` compartilhado; nenhum schema redundante criado). Domain com dataclasses frozen (`PublicError`, `ErrorDefinition`) e enum `ErrorCategory` (11 valores de `ERRORS.md`), mapping exceção→erro público versionado; AI e Storage permanecem read-only e não foram escritos. Sem nova dependência, migration ou workflow. Linhas adicionais acima: domain, testes, exemplos válido/inválido, projeção `05-contracts`, manifesto e artefatos derivados de auditoria.
