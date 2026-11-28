# File plan — FOUND-0062

**Status:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe ed265471ec3a.

A [issue excepcional](../../issues/exceptional/FOUND-0062.md) autoriza trabalho CATALOG sem sprint, milestone ou Project. A ampliação abaixo registra todos os paths do diff, inclusive as matrizes e registros derivados do 10-audit regenerados por `make audit-sync` e `validate_final_readiness.py --update`. As linhas pertencem à ocorrência excepcional; o registro de colisões não recebe novas entradas. O módulo `geo_0102_*` do domain é renomeado para `data_source.py`.

## Ampliação PHASE_F_ADMIN

| Categoria | Operação | Caminho | Owner |
| --- | --- | --- | --- |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/03-architecture/DECISION_REGISTER.md` | CATALOG |
| PHASE_F_ADMIN | `CREATE` | `/03-architecture/adrs/ADR-085-modelo-unico-de-datasource-e-providerpolicy-no-catalog.md` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/03-architecture/adrs/README.md` | CATALOG |
| PHASE_F_ADMIN | `CREATE` | `/08-delivery/file-plans/exceptional/FOUND-0062.md` | CATALOG |
| PHASE_F_ADMIN | `CREATE` | `/08-delivery/issues/exceptional/FOUND-0062.md` | CATALOG |
| PHASE_F_ADMIN | `CREATE` | `/08-delivery/test-plans/exceptional/FOUND-0062.md` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/PHASE_C_ADR_CONTEXT_MATRIX.csv` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/PHASE_D_ADR_MATRIX.csv` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/architecture-doctor.json` | CATALOG |
| PHASE_F_ADMIN | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0062/sem-sprint/review.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-a-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-b-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-c-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-d-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/README.md` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/adapters/geo_0102_modelar_datasource_e_providerpolicy.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/application/geo_0102_modelar_datasource_e_providerpolicy.py` | CATALOG |
| PHASE_F_ADMIN | `CREATE` | `/contexts/catalog/domain/data_source.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/domain/provider_policy.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/domain/remote_source.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/tests/test_geo_0102_modelar_datasource_e_providerpolicy.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/contexts/catalog/tests/test_provider_policy.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/platform/geo-primitives/contracts/geo_0102_modelar_datasource_e_providerpolicy.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/tools/architecture/check_duplicate_types.py` | CATALOG |
| PHASE_F_ADMIN | `DELETE` | `/contexts/catalog/domain/geo_0102_modelar_datasource_e_providerpolicy.py` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/briefs/GEO-0102@1.1.md` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/08-delivery/file-plans/GEO-0102.md` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | CATALOG |
| PHASE_F_ADMIN | `MODIFY_EXISTING` | `/06-quality/RELEASE_GATES.md` | CATALOG |
