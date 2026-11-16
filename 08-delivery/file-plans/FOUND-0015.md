# Plano de arquivos — FOUND-0015

- **Issue:** Definir schema base multi-tenant
- **Owner primário:** `Identity`
- **Status:** `IMPLEMENTED_WITH_VALIDATION_LIMITATIONS`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Projetar tenant, organization, membership e project scopes desde a primeira migration. |

## Arquivos por ocorrência

### FOUND-0015@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0015.md` | Identity | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0015.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0015.md` | Identity | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0015/A0.2/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/found_0015_definir_schema_base_multi_tenant_persistence.json` | Identity | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada pelo Owner — 2026-11-16 00:39

Issue #83 > file plan > test plan. Writer único: Codex/vmpipe 061600b5e840.
Sem escrita em Projects; project_id opaco, sem FK cross-context.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/domain/tenancy.py` | Identity | `EXISTS` | YES |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/tests/test_tenancy.py` | Identity | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/migrations/identity/202611160039_identity_tenancy.sql` | Identity | `EXISTS` | YES |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/examples/valid/found-0015.json` | Identity | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/examples/invalid/found-0015.json` | Identity | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Identity | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Identity | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Identity | `EXISTS` | NO |

Reconciliação de registros e artefatos derivados autorizada pelas decisões permanentes; sem alteração de requisitos ou contagem de gates. Rollback: remover somente o diff isolado antes de integração; depois, revert revisado, preservando evidência.

Registro do contrato obrigatório (decisões permanentes: manifests e registros derivados):
- `/platform/contracts-kernel/contracts-manifest.json` — Identity, CREATE_OR_MODIFY, PHASE_F_ADMIN; necessário ao sync_contract_registry.
- `/05-contracts/found_0015_definir_schema_base_multi_tenant_persistence.json` — Identity, CREATE_OR_MODIFY, PHASE_F_ADMIN; necessário ao sync_contract_registry.

- `/10-audit/occurrence_dependencies.py` — Identity, MODIFY_EXISTING, PHASE_F_ADMIN: reconciliar contagem canônica (2029 → 2042; DELIVERY 955 → 960; PHASE_F_ADMIN 797 → 805; EVIDENCE 277 inalterado). Cinco entregáveis e oito registros/configurações necessários, sem novos critérios.

- `/10-audit/phase-b-validation.json` — Identity, MODIFY_EXISTING, PHASE_F_ADMIN: renovar hash do checker de dependências após reconciliação.

- `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` — Identity, MODIFY_EXISTING, PHASE_F_ADMIN: hash factual do checker revalidado, sem inventar revisão.
