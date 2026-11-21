# Plano de arquivos — FOUND-0051

- **Issue:** Definir API-first e geração de clientes
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Fixar versionamento, OpenAPI e compatibilidade de clientes. |

## Arquivos por ocorrência

### FOUND-0051@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0051.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0051.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0051.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0051/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-public/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/tests/test_api_first_openapi.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-public/API.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/05-contracts/API.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/architecture/api-first-client-generation.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 8b16dd259bf4

A row `DELIVERY` `/platform/contracts-kernel/api/found_0051_definir_api_first_e_geracao_de_clientes.yaml` estava stale: o diretório `api` não existe e fora de `/contexts/<ctx>/` o `/platform/` só aceita `contracts-kernel`. Reconciliada para o contrato OpenAPI 3.1 estrutural `/platform/contracts-kernel/contracts-public/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json` (JSON, para validar sem dependência nova; precedente FOUND-0044). A row `/apps/web/src/contracts/found_0051_definir_api_first_e_geracao_de_clientes.ts` é projeção de consumidor frontend stale e foi removida; consumidores permanecem read-only.

## Ampliação autorizada — tarefa vmpipe 8b16dd259bf4

Owner PLATFORM. Sem endpoint de negócio, sem nova dependência, migration ou workflow. Linhas adicionais acima: teste de conformidade, projeção `05-contracts`, `API.md` (fonte e projeção), decisão/inventário de adiados/limitação do compatibility gate em `platform/architecture`, manifesto, mais as matrizes e registros derivados do 10-audit regenerados por `make audit-sync` (não editados à mão).
