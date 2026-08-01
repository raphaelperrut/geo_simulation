# Plano de arquivos — FOUND-0005

- **Issue:** Gerar skeleton de domain e application
- **Owner primário:** `PLATFORM`
- **Status:** `EXECUTED_REVIEW_PENDING`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.
- **Decisões do Owner:** `OD-F5-B1` autoriza exatamente os 42 paths enumerados; `OD-F5-B2` define `/10-audit/evidence/FOUND-0005/A0.1/review.json` como o único bundle físico.
- **Modo:** `SINGLE_OWNER / SINGLE_WRITER / DEDICATED_WORKTREE / AUTHORIZED_PATHS_ONLY / FAIL_CLOSED`.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Criar apenas abstrações mínimas, sem inventar regra de produto. |

## Arquivos por ocorrência

### FOUND-0005@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE` | `/contexts/__init__.py` | PLATFORM | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/identity/__init__.py` | Identity | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/identity/domain/__init__.py` | Identity | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/identity/application/__init__.py` | Identity | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/projects/__init__.py` | Projects | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/projects/domain/__init__.py` | Projects | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/projects/application/__init__.py` | Projects | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/catalog/__init__.py` | Catalog | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/catalog/domain/__init__.py` | Catalog | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/catalog/application/__init__.py` | Catalog | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/raster/__init__.py` | Raster | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/raster/domain/__init__.py` | Raster | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/raster/application/__init__.py` | Raster | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/editing/__init__.py` | Editing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/editing/domain/__init__.py` | Editing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/editing/application/__init__.py` | Editing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/segmentation/__init__.py` | Segmentation | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/segmentation/domain/__init__.py` | Segmentation | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/segmentation/application/__init__.py` | Segmentation | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/ai/__init__.py` | AI | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/ai/domain/__init__.py` | AI | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/ai/application/__init__.py` | AI | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/storage/__init__.py` | Storage | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/storage/domain/__init__.py` | Storage | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/storage/application/__init__.py` | Storage | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/processing/__init__.py` | Processing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/processing/domain/__init__.py` | Processing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/processing/application/__init__.py` | Processing | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/analysis/__init__.py` | Analysis | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/analysis/domain/__init__.py` | Analysis | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/contexts/analysis/application/__init__.py` | Analysis | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/tools/scaffolding/generate_context_skeleton.py` | PLATFORM | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/tools/scaffolding/tests/test_generate_context_skeleton.py` | QA | `PLANNED_NOT_CREATED` | NO |
| `EVIDENCE` | `CREATE` | `/10-audit/evidence/FOUND-0005/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/README.md` | Architect | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0005.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0005.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0005.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA | `EXISTS` | DOCUMENT_ONLY |

Total autorizado: `42` paths (`34 CREATE`, incluindo 31 markers, e `8 MODIFY_EXISTING`). Nenhum path adicional está implicitamente autorizado.

Estado operacional após a implementação: `42/42` paths materializados ou modificados conforme a operação autorizada; `0` extras. Os valores `PLANNED_NOT_CREATED` da tabela preservam o estado de autorização anterior à materialização; o estado físico reproduzível está em `PHASE_F_FILE_PLAN_MATRIX.csv` (`EXISTS`) e no evidence bundle.

## Review, evidência e rollback

- O evidence bundle é único e físico; os seis critérios ficam dentro de `review.json` e nas colunas próprias das matrizes, sem fragmentos.
- A review formal ocorrerá em sessão posterior `REVIEW_ONLY / READ_ONLY`, com até duas rodadas amplas de no máximo 90 minutos cada.
- Antes do merge, rollback limita-se aos commits isolados da branch/worktree. Depois do merge, usar branch dedicada e PR revisada com `git revert`, preservando a evidência.

Mudança fora desta lista exige nova autorização explícita do Owner e parada `FAIL_CLOSED` antes da escrita.
