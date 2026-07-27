# Plano de arquivos — FOUND-0013

- **Issue:** Atualizar AGENTS e context packs para A0
- **Owner primário:** `PLATFORM`
- **Status:** `IN_PROGRESS` — implementação writer materializada; review e
  merge pendentes
- **Regra:** a tabela autoriza somente os paths e operações exatos; autorização
  de escrita não substitui requisito, ADR, contrato ou critério.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. |

## Arquivos por ocorrência

### FOUND-0013@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0013.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0013.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0013.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0013/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/AGENTS.md` | Tech Lead | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/01-orchestration/context-packs/domain-contexts.md` | Architect | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Baseline preparatória e implementação principal

A autorização preparatória já está integrada na baseline da implementação
principal. O universo da ocorrência permanece com exatamente dez paths; nenhum
décimo primeiro path foi adicionado.

Estado físico e operacional writer:

| Path | Estado writer |
|---|---|
| `/AGENTS.md` | `MODIFIED` |
| `/01-orchestration/context-packs/domain-contexts.md` | `MODIFIED` |
| `/08-delivery/issues/FOUND-0013.md` | `MODIFIED` |
| `/08-delivery/file-plans/FOUND-0013.md` | `MODIFIED` |
| `/08-delivery/test-plans/FOUND-0013.md` | `MODIFIED` |
| `/10-audit/evidence/FOUND-0013/A0.1/review.json` | `CREATED / EXISTS` |
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `MODIFIED`, somente `PLANNED_NOT_CREATED → EXISTS` no bundle |
| `/10-audit/final-readiness-validation.json` | `REGENERATED` pelo writer canônico |
| `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | `NO_DIFF`; planned evidence já estava correto e o schema exige `NOT_EXECUTED/MAPPED_NOT_RUN` |
| `/10-audit/phase-f-validation.json` | `NO_DIFF`; writer executado e projeção permaneceu byte-idêntica |

As projeções são regeneradas somente por `validate_phase_f.py` e
`validate_final_readiness.py --update`; edição manual continua proibida.

## Decisões aprovadas pelo Owner

- **DR-01:** adotar `AGENTS` híbrido, com regras permanentes curtas e
  roteamento determinístico.
- **DR-02:** não materializar context packs por sessão; reutilizar packs por
  papel e superfície, manter modos de sessão no `AGENTS.md` e preservar
  `domain-contexts.md` como guard DDD externo.
- **DR-03:** manter `01-orchestration/context-packs/`.
- **DR-04:** usar Markdown, sem schema novo.
- **DR-05:** selecionar documentos pelo `AGENTS.md` a partir de ocorrência,
  papel e superfície canônicos; o prompt pode restringir conteúdo opcional,
  nunca remover documento obrigatório.
- **DR-06:** usar autoridade separada por domínio, sem precedência linear
  global; conflito não resolvido exige fail-closed.
- **DR-07:** classificar documentos como `MANDATORY`, `CONDITIONAL` e
  `OPTIONAL`, sem limite numérico arbitrário.
- **DR-08:** usar validators existentes e testes documentais específicos, sem
  criar validator, fixture, harness ou workflow.
- **DR-09:** não registrar estado transitório de issue, PR, branch, SHA ou gate
  no `AGENTS.md`.
- **DR-10:** nested `AGENTS`, packs definitivos por bounded context e ownership
  DDD permanecem `DEFERRED_TO_FOUND_0003`.
- **DR-11:** não alterar `CODEOWNERS`.
- **DR-12:** atualizar atomicamente
  `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`,
  `/10-audit/phase-f-validation.json` e
  `/10-audit/final-readiness-validation.json`.
- **DR-13:** propagar canonicamente a evidência agregada: os critérios
  `AC-FOUND-0013-GATE-01` a `AC-FOUND-0013-GATE-06` devem apontar, em toda
  fonte normativa aplicável, para
  `/10-audit/evidence/FOUND-0013/A0.1/review.json`; bundles individuais em
  subdiretório por gate não pertencem ao modelo aprovado, não devem ser
  criados nem permanecer como planned evidence.

## Estado de review

A implementação principal está materializada para entrega em PR draft.
`GATE-05` permanece `NOT_EXECUTED`; a ocorrência não está `DONE`, não foi
integrada e não encerra a issue antes de review e POST_MERGE próprios. Nested
`AGENTS`, packs por Bounded Context e ownership DDD continuam
`DEFERRED_TO_FOUND_0003`.

## Rollback

Antes da integração, descartar ou reverter somente os commits e paths desta
branch. Após push, usar novo commit de revert ou fechar a PR, sem reescrever
histórico nem usar force push. Após eventual integração, reverter o commit
integrado em branch dedicada, restaurar somente as linhas autorizadas das
matrizes, regenerar as duas projeções pelos writers canônicos, validar e abrir
PR de rollback. Evidência integrada deve ser preservada ou supersedida, nunca
apagada.
