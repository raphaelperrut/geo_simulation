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
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pytest.ini` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/playwright.config.ts` | QA/Frontend | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/README.md` | QA | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões do Dono aplicáveis a este plano

Origem: pedido do Dono da tarefa vmpipe `eddbcb7c1d9a` (re-execução integral da FOUND-0009, issue #16). Estas decisões resolvem conflitos e têm autoridade sobre o plano; não há aprovação independente adicional registrada aqui, e o review independente (Tech Lead + QA) continua obrigatório antes do merge/DONE.

1. **Reconciliação canônica:** autorizada apenas na medida necessária para criar `/10-audit/evidence/FOUND-0009/A0.1/review.json` (matriz de planejamento e demais registros exigidos pelo `AGENTS.md`). Na parte 4, o registro canônico explicitado na seção de reconciliação abaixo é reconciliado; cada registro efetivamente alterado em parte posterior deve ser acrescentado à tabela de arquivos acima, com owner e justificativa, e passar por review.
2. **Taxonomia de marcadores de `/pytest.ini`:** exatamente 6 marcadores — `unit`, `contract_api`, `integration_database`, `geo`, `ai_conformance`, `e2e`. O test plan da FOUND-0009 deve ficar coerente com essa taxonomia.
3. **`/tests/README.md`:** deve refletir o `/pytest.ini` criado.

Evidências por critério (`AC-FOUND-0009-GATE-01..06`) são geradas em `/10-audit/evidence/FOUND-0009/gates/` na etapa de handoff, não por este documento.

## Reconciliação da parte 4

Autorização: decisões do Dono de 15/11, 03:30 e decisões permanentes. A matriz registra a evidência como EXISTS e o path administrativo adicional autorizado é `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` (MODIFY_EXISTING, owner PLATFORM, DOCUMENT_ONLY), somente para reconciliar PLANNED_NOT_CREATED → EXISTS desta evidência. A quantidade de linhas permanece 2029; não há mudança de contagens nem necessidade de atualizar a projeção de prontidão. Não há mudança de critérios, runtime ou ownership de negócio. Rollback pré-integração: restaurar somente estas alterações isoladas e remover a evidência ainda não integrada. Review Tech Lead + QA permanece pendente.

## Reconciliação da parte 7

Decisão do Dono: sempre reconciliar arquivos planejados criados na mesma parte.
Owner QA para `/tests/README.md`; PLATFORM para a reconciliação documental.
Paths adicionais autorizados nesta parte (MODIFY_EXISTING, DOCUMENT_ONLY):
`/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` e
`/10-audit/final-readiness-validation.json` (projeção derivada, se alterada).
O file plan também corrige pytest.ini para EXISTS, como já consta na matriz.
A matriz muda somente o README de PLANNED_NOT_CREATED para EXISTS; permanecem
2029 linhas, sem inclusão de entradas nem alteração na contagem de linhas.
Regenerar com `python 10-audit/sync_contract_registry.py` e
`python 10-audit/validate_final_readiness.py --update`.
Makefile, manifestos e lockfiles autorizados pelo Dono pertencem às demais
partes: esta parte não os altera nem declara make test ou Playwright existentes.
Evidências de gates e revisão humana independente permanecem pendentes.
Rollback: restaurar somente estas alterações isoladas e remover o README antes
da integração; depois, usar revert revisado, preservando evidências.

Projeção regenerada: repository_files 1546→1563 (inventário atual, incluindo
este README); json_files_checked 232→233 e csv_files_checked 41→43
(inventários atuais, sem criar JSON/CSV nesta parte); markdown_links_checked
2433→2442 (cinco links locais do README e quatro de defasagem anterior). Os totais anteriores estavam
parcialmente defasados na baseline; os novos são calculados pelo gerador,
não representam 17 novos arquivos criados nesta parte. As 2029 linhas do
file plan e os 69 paths compartilhados/colisões permanecem iguais.

## Reconciliação da parte 6

Autorização: decisão do Dono de 15/11, 04:12. Criação de
`/playwright.config.ts` (QA/Frontend), com coleta restrita a `tests/e2e/**/*.spec.ts`.
Sem servidor, URL, autenticação ou jornadas de produto configurados.
A configuração exporta um objeto simples aceito pelo Playwright; não importa
pacotes ausentes. A dependência e a execução E2E permanecem pendentes nas demais
partes; ausência de testes não representa PASS.
Paths adicionais MODIFY_EXISTING, DOCUMENT_ONLY: `/tests/README.md` (QA),
`/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` (PLATFORM) e
`/10-audit/final-readiness-validation.json` (PLATFORM, derivado).
A matriz muda somente o estado do Playwright para EXISTS; mantém 2029 linhas.
Na projeção derivada, repository_files aumenta de 1563 para 1564 pela criação
da configuração; os demais totais permanecem iguais.
Regenerar pelos comandos canônicos sync_contract_registry.py e
validate_final_readiness.py --update. Não há mudança nas contagens esperadas
dos testes: os registros não são adicionados ou removidos.
Review Tech Lead + QA independente permanece pendente. Rollback pré-integração:
remover somente a configuração e restaurar estas alterações documentais;
após integração, usar revert revisado e preservar evidências.
