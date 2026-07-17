# Portabilidade, dependências escondidas e estratégia de saída

- **Status:** `APPROVED`
- **Data:** 2026-07-16
- **ADR:** ADR-078

## Princípio

Open source não elimina lock-in. O repositório reconhece lock-in de API, dados, operação, GPU/runtime, conhecimento e licenciamento. Componentes críticos devem possuir formato exportável, port/adapter, conformance test e procedimento de reconstrução.

## Matriz de portabilidade

| Componente | Lock-in principal | Formato/contrato de saída | Teste de saída |
|---|---|---|---|
| PostgreSQL/PostGIS | SQL/extensões/migrations | dump lógico + schema/migrations + GeoPackage/Parquet quando aplicável | restore limpo e reconciliação |
| S3/MinIO | object API/naming/metadata | objetos + checksums + Artifact/Delivery manifests | cópia para provider alternativo e hash match |
| Redis/Celery | protocolo/task metadata | nenhum estado autoritativo no broker; Job/TaskAttempt no Postgres | reconstruir filas a partir do estado |
| Keycloak/OIDC | realm/roles/claims | export de realm + modelo canônico Principal/Membership | login e autorização por provider alternativo |
| CUDA/PyTorch | drivers/kernel/runtime | AIBackend + ModelManifest + container digest | backend equivalente ou fallback aprovado |
| Qwen/LaMa/SAM/SDXL | checkpoint/licença/comportamento | checkpoint hash, licença, benchmark e capability registry | rerun scorecard com backend substituto |
| TiTiler/MapLibre | APIs e estilo | COG/STAC/OGC/OpenAPI/MapLibre style versionado | cliente/serviço alternativo lê o mesmo produto |
| observabilidade | query/dashboard/vendor | OpenTelemetry + export de dashboards/alerts | ingestão em backend alternativo |
| CI/registry | workflow/provenance | containers OCI, SBOM, provenance, scripts reproduzíveis | build/promotion fora do fornecedor atual |

## Dependências escondidas proibidas

- credencial pessoal de mantenedor;
- imagem/tag mutável ou download não fixado;
- serviço externo sem owner, contrato, limite, licença e fallback;
- dado de referência sem snapshot/hash/linhagem;
- algoritmo cujo único conhecimento está em uma pessoa;
- procedimento manual sem runbook e evidência;
- cliente dependente de internals em vez de contrato público.

## Exit rehearsal

Antes de produção, cada componente classificado `CRITICAL` executa:

1. inventário e export;
2. verificação de hashes/contagens;
3. reconstrução em ambiente limpo ou provider alternativo;
4. replay de workflow representativo;
5. comparação de autorização, lineage, outputs e auditoria;
6. rollback para a origem;
7. registro de tempo, perda, custo e lacunas.

Falha de exit rehearsal não obriga migração imediata, mas bloqueia alegação de baixo lock-in e exige risco aceito pelo Owner/CTO.

<!-- PHASE_G_V2_PORTABILITY_START -->
## Registro controlado — revalidação v2

A matriz genérica é complementada por `10-audit/PHASE_G_CRITICAL_DEPENDENCY_REGISTER.csv`, que registra dependência concreta, criticidade, owner, contrato/export, pin/hash, fallback, exit test e estado. Entrada `REGISTERED_NOT_REHEARSED` não autoriza alegação de baixo lock-in. Credencial pessoal, versão mutável ou componente crítico sem owner é blocker de A0/produção conforme o pacote aplicável.
<!-- PHASE_G_V2_PORTABILITY_END -->
