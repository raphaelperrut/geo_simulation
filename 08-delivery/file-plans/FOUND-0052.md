# Plano de arquivos — FOUND-0052

- **Issue:** Definir fronteira do cliente GIS opcional
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Documentar consumo por API/OGC/artefatos sem acesso privilegiado. |

## Arquivos por ocorrência

### FOUND-0052@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0052.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0052.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0052.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0052/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-public/GIS-CLIENT-BOUNDARY.md` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/tests/test_gis_client_boundary.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/GIS-CLIENT-BOUNDARY.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-public/API.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/05-contracts/API.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe ca6b3ab36799

A row `DELIVERY` `/platform/contracts-kernel/api/found_0052_definir_fronteira_do_cliente_gis_opcional.yaml` estava stale: o diretório `api` não existe. Reconciliada para o contrato markdown `/platform/contracts-kernel/contracts-public/GIS-CLIENT-BOUNDARY.md` (precedente FOUND-0044; sem OpenAPI nem JSON Schema; OpenAPI da FOUND-0051 não estendido).

## Ampliação autorizada — tarefa vmpipe ca6b3ab36799

Owner PLATFORM; contextos consumidores read-only; sem endpoint de negócio, dependência, migration ou workflow. Linhas adicionais (`PHASE_F_ADMIN`): projeção `05-contracts/GIS-CLIENT-BOUNDARY.md`, ponteiros em `API.md` (fonte e projeção), manifesto, e `/Makefile` — alvo `test` passa a executar `python -m unittest discover -s platform/contracts-kernel/tests -p 'test_*.py'` (o teste da FOUND-0051 não rodava no `make test`). Teste de conformidade `test_gis_client_boundary.py` (`DELIVERY`) é `unittest.TestCase` com marker `contract_api`, para ser coletado tanto pelo unittest quanto por `pytest -m contract_api`. Matrizes do 10-audit regeneradas por `make audit-sync` (não editadas à mão).
