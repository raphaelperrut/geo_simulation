<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0030@A0.3

Centralizar transformações e testes numéricos conhecidos.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0029@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Raster · `/08-delivery/issues/FOUND-0030.md`, `/08-delivery/file-plans/FOUND-0030.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0030.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0030/A0.3/review.json`
- `CREATE_OR_MODIFY` · Geospatial Contract Owner · `/contexts/raster/contracts-public/found_0030_definir_primitives_telamaparasterpixel.json`, `/contexts/raster/contracts-public/examples/valid/found-0030.json`, `/contexts/raster/contracts-public/examples/invalid/found-0030.json`
- `CREATE_OR_MODIFY` · Raster · `/contexts/raster/domain/screen_map_raster_pixel.py`, `/contexts/raster/adapters/screen_map_raster_pixel.py`, `/contexts/raster/tests/test_screen_map_raster_pixel.py`, `/05-contracts/found_0030_definir_primitives_telamaparasterpixel.json`

## Verificação

- `AC-FOUND-0030-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0030-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0030-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0030-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0030-GATE-05` · revisão independente concluída;
- `AC-FOUND-0030-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pnpm test`, `pnpm e2e`, `pytest -m geo`

[Spec](../issues/FOUND-0030.md) · [File plan](../file-plans/FOUND-0030.md) · [Test plan](../test-plans/FOUND-0030.md)
