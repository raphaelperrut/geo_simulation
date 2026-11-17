# Plano de arquivos — FOUND-0034

- **Issue:** Materializar Prompt Bundle Contract
- **Owner primário:** `AI`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Definir bundle reproduzível, hashes e compiler metadata. |

## Arquivos por ocorrência

### FOUND-0034@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0034.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0034.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0034.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0034/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0034_materializar_prompt_bundle_contract.json` | AI Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/PROMPT_BUNDLE.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada — tarefa vmpipe a50671e91169

Owner AI, writer único Codex/vmpipe; dispensa de preflight vmpipe (ADR-083).
Catalog e Editing permanecem consumidores read-only. Fontes: issue #102 e decisões do Owner.
Schema compartilhado recebe somente constraints de valores já aprovadas na seção 6;
projeções são derivadas pelo registry. Adapter contém parsing YAML seguro e checks de binding,
sem compiler, storage ou dispatcher. Sem nova dependência, migration ou workflow.
Os paths novos não colidem com writer local concorrente; paths centrais são escritos sequencialmente.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/domain/prompt_bundle.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/adapters/prompt_bundle.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/tests/test_prompt_bundle.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/valid/found-0034.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/invalid/found-0034.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/schemas/prompt-bundle.schema.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0034_materializar_prompt_bundle_contract.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/05-contracts/schemas/prompt-bundle.schema.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
