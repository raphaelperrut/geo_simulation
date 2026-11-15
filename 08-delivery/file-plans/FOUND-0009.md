# Plano de arquivos — FOUND-0009

- **Issue:** Configurar testes por camada e package
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Separar unit, contract, integration e E2E com marcadores claros. |

## Arquivos por ocorrência

### FOUND-0009@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0009.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0009.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0009.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0009/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pytest.ini` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/playwright.config.ts` | QA/Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/README.md` | QA | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões do Dono aplicáveis a este plano

Origem: pedido do Dono da tarefa vmpipe `eddbcb7c1d9a` (re-execução integral da FOUND-0009, issue #16). Estas decisões resolvem conflitos e têm autoridade sobre o plano; não há aprovação independente adicional registrada aqui, e o review independente (Tech Lead + QA) continua obrigatório antes do merge/DONE.

1. **Reconciliação canônica:** autorizada apenas na medida necessária para criar `/10-audit/evidence/FOUND-0009/A0.1/review.json` (matriz de planejamento e demais registros exigidos pelo `AGENTS.md`). Na parte 4, o registro canônico explicitado na seção de reconciliação abaixo é reconciliado; cada registro efetivamente alterado em parte posterior deve ser acrescentado à tabela de arquivos acima, com owner e justificativa, e passar por review.
2. **Taxonomia de marcadores de `/pytest.ini`:** exatamente 6 marcadores — `unit`, `contract_api`, `integration_database`, `geo`, `ai_conformance`, `e2e`. O test plan da FOUND-0009 deve ficar coerente com essa taxonomia.
3. **`/tests/README.md`:** deve refletir o `/pytest.ini` criado.

Evidências por critério (`AC-FOUND-0009-GATE-01..06`) são geradas em `/10-audit/evidence/FOUND-0009/gates/` na etapa de handoff, não por este documento.

## Reconciliação da parte 4

Autorização: decisões do Dono de 15/11, 03:30 e decisões permanentes. A matriz registra a evidência como EXISTS e o path administrativo adicional autorizado é `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` (MODIFY_EXISTING, owner PLATFORM, DOCUMENT_ONLY), somente para reconciliar PLANNED_NOT_CREATED → EXISTS desta evidência. A quantidade de linhas permanece 2029; não há mudança de contagens nem necessidade de atualizar a projeção de prontidão. Não há mudança de critérios, runtime ou ownership de negócio. Rollback pré-integração: restaurar somente estas alterações isoladas e remover a evidência ainda não integrada. Review Tech Lead + QA permanece pendente.
