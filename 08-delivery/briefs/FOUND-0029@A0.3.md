<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0029@A0.3

Transformar invariantes de CRS/grade em schemas e fixtures.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0006@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Raster · `/08-delivery/issues/FOUND-0029.md`, `/08-delivery/file-plans/FOUND-0029.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0029.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0029/A0.3/review.json`
- `CREATE_OR_MODIFY` · Geospatial Contract Owner · `/contexts/raster/contracts-public/found_0029_materializar_geospatial_reference_contract.json`, `/contexts/raster/contracts-public/examples/valid/found-0029.json`, `/contexts/raster/contracts-public/examples/invalid/found-0029.json`
- `CREATE_OR_MODIFY` · Raster · `/contexts/raster/domain/geospatial_reference.py`, `/contexts/raster/adapters/geospatial_reference.py`, `/contexts/raster/tests/test_geospatial_reference.py`, `/05-contracts/found_0029_materializar_geospatial_reference_contract.json`

## Verificação

- `AC-FOUND-0029-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0029-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0029-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0029-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0029-GATE-05` · revisão independente concluída;
- `AC-FOUND-0029-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m geo`

[Spec](../issues/FOUND-0029.md) · [File plan](../file-plans/FOUND-0029.md) · [Test plan](../test-plans/FOUND-0029.md)
