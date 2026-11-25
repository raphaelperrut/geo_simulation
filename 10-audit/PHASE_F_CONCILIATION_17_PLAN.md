# Plano de conciliação — FOUND-0057 (17 pares / 18 bindings da Fase F)

Status: IMPLEMENTED_PENDING_CI. Escopo PLATFORM; ocorrência corretiva excepcional, fora das 230 issues e 245 ocorrências funcionais, sem sprint/milestone/épico/Project. Fonte normativa: corpo da issue #312.

## Modos ratificados (todos native_projectable=NO)

| Modo | Bindings | Significado |
|---|---:|---|
| CONTRACT_GATE_NO_FULL_CLOSURE | 6 | contrato estável não implica capacidade aprovada |
| CONTRACT_AND_EVIDENCE_GATE | 2 | exige evidência específica e verificável |
| CONTRACT_AND_INTEGRATION_GATE | 10 | exige integração real, não mock |

## Inventário (consumidor ← produtor)

- CONTRACT_GATE_NO_FULL_CLOSURE: GEO-0705@2.1←GEO-0703@1.7; GEO-0801@1.9←GEO-0703@1.7; GEO-0801@2.3←GEO-0703@1.7; GEO-1601@1.10←GEO-0703@1.7; GEO-2004@3.2←GEO-0703@1.7; GEO-2904@3.4←GEO-0902@1.8
- CONTRACT_AND_EVIDENCE_GATE: GEO-0706@2.1←GEO-0703@1.7; GEO-1005@2.2←GEO-1001@1.9
- CONTRACT_AND_INTEGRATION_GATE: GEO-0708@2.1←GEO-0703@1.7; GEO-1004@1.9←GEO-0902@1.8; GEO-1701@1.10←GEO-0902@1.8; GEO-2503@2.9←GEO-0902@1.8; GEO-2601@1.11←GEO-0902@1.8; GEO-1101@2.4←GEO-1001@1.9; GEO-1202@1.9←GEO-1001@1.9; GEO-1301@2.5←GEO-1001@1.9; GEO-1401@2.6←GEO-1001@1.9; GEO-1502@3.1←GEO-1001@1.9

17 pares / 18 bindings (GEO-0801 tem 2 ocorrências ligadas a GEO-0703).

## Delta (valores recalculados)

- issue_closure_bindings 403 → 385 (−18); novos: 6 / 2 / 10.
- native_projectable_derived 294 → 277 (−17: os 17 pares eram YES e passam a NO).
- Inalterados: 81 relações B, 80 ISSUE_CLOSURE normativas, 1 OCCURRENCE_EVIDENCE, 6 bindings OE, 304 derivadas, 385 pares, 409 bindings, manifest.json.

## Alterações

- Matrizes F (dependência, issue, ocorrência): somente dependency_mode e native_projectable dos bindings-alvo (e do par na matriz de dependências). Tabelas de projeção dos reviews dos Sprints 1.9, 1.11, 2.2, 2.6, 2.9 e 3.2 regeneradas (o Sprint 3.2, fora dos 5 listados, contém GEO-2004@3.2; ampliação PHASE_F_ADMIN).
- Ampliações PHASE_F_ADMIN adicionais (artefatos derivados regenerados por `make audit-sync` / `validate_final_readiness.py --update`, não editados à mão; só hashes/contagens): 10-audit/architecture-doctor.json, 10-audit/final-readiness-validation.json, 10-audit/phase-f-reviews/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md.
- occurrence_dependencies.py: validate_model aceita os 3 modos (derivados apenas, forçam NO); dependency_satisfied exige o mapa de evidência verificado e nunca equivale a PASS funcional; novas métricas por modo.
- Testes: contagens e novos casos positivos/negativos em 10-audit/tests/test_occurrence_dependencies.py.
- Hashes do attestation e phase-b/f-validation.json regenerados; docs (DAG, modelo operacional, relatório F) sincronizados.

## Limitações e handoff

Suíte pytest completa e make doctor não executados no sandbox (PENDING_CI_RUN; prova = CI do PR). Sem mutação remota; 12 vínculos nativos não tocados. HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV (expiração OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER). Referência: tarefa vmpipe 2f04842c44c7.
