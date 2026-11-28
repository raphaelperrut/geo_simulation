# Test plan — FOUND-0062

**Status:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe ed265471ec3a.

A [issue excepcional](../../issues/exceptional/FOUND-0062.md) tem uma ocorrência autorizada sem sprint. O seletor e os oráculos abaixo exercitam a entrega.

| Verificação | Comando | Oráculo |
| --- | --- | --- |
| Comportamento preservado | `.venv/bin/python -m pytest -q contexts/catalog/tests/test_geo_0102_modelar_datasource_e_providerpolicy.py contexts/catalog/tests/test_provider_policy.py contexts/catalog/tests/test_remote_source.py` | 178 testes passam: cross-tenant, bloqueios, GeoSpec, UUIDv7, attestation, vigência. |
| Catalog completo | `.venv/bin/python -m pytest -q contexts/catalog` | 227 testes passam. |
| Duplicação de tipos | `.venv/bin/python tools/architecture/check_duplicate_types.py` | Exit 0 com allowlist sem entradas do catalog. |
| Auditoria e validações locais | `make lint`, `make typecheck`, `make test`, `make audit-sync`, `.venv/bin/python 10-audit/validate_final_readiness.py --check` | Exit code 0 para cada comando. |
| Validação no CI | `make doctor` e suíte pytest completa | Resultados do CI do PR. |

## Contagens

- **178** testes nos três arquivos focais e **227** em `contexts/catalog`, medidos com pytest no estado final.
- O file plan lista **33** linhas, todas `PHASE_F_ADMIN` (uma por arquivo do diff mais a remoção do módulo `geo_0102_*`; o diff inclui o file plan e a ficha da GEO-0102, cujo path do domain passou a `data_source.py`).
