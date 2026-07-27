# Plano de arquivos — FOUND-0013

- **Issue:** Atualizar AGENTS e context packs para A0
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0013/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/AGENTS.md` | Tech Lead | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/01-orchestration/context-packs/domain-contexts.md` | Architect | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Autorização preparatória atômica

Esta autorização remove somente
`FOUND_0013_PLANNING_BLOCKED_FILE_PLAN`. A PR preparatória altera, como uma
unidade atômica, exatamente o file plan, o test plan, a matriz canônica de
critérios, a matriz F e suas duas projeções canônicas. Ela não executa o
objetivo funcional da FOUND-0013, não altera os dois itens `DELIVERY`, não cria
evidência e não promove o status `PLANNED_NOT_IMPLEMENTED`.

O path set exclusivo da PR preparatória é:

1. `/08-delivery/file-plans/FOUND-0013.md`;
2. `/08-delivery/test-plans/FOUND-0013.md`;
3. `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`;
4. `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`;
5. `/10-audit/phase-f-validation.json`;
6. `/10-audit/final-readiness-validation.json`.

Os quatro caminhos de `10-audit/` são administrativos, existentes e
`DOCUMENT_ONLY`. `PHASE_F_CRITERIA_TEST_MATRIX.csv` é a fonte normativa da
Fase F para planned evidence e estados dos critérios. As projeções devem ser
regeneradas somente por `validate_phase_f.py` e
`validate_final_readiness.py --update`; edição manual é proibida. Nenhum sétimo
caminho está autorizado para a PR preparatória.

O universo autorizado da ocorrência contém exatamente dez caminhos únicos:
os seis caminhos da PR preparatória, a issue documental, o bundle agregado
futuro e os dois itens `DELIVERY`. A correção do finding
`TEST-01 — AGGREGATED_EVIDENCE_NOT_PROPAGATED_TO_CANONICAL_MATRIX` não é
declarada concluída antes dos oráculos e validators finais.

O bundle agregado
`/10-audit/evidence/FOUND-0013/A0.1/review.json` permanece
`PLANNED_NOT_CREATED` e fisicamente ausente. Sua criação pertence à futura PR
principal, junto com resultados factuais por critério e review independente.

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

## Separação entre PRs

A PR preparatória autoriza os caminhos administrativos e sincroniza as
projeções. A futura PR principal poderá modificar somente os itens de entrega
já planejados após novo preflight e review; nested `AGENTS`, packs por bounded
context e ownership DDD continuam `DEFERRED_TO_FOUND_0003`. Esta preparação
não inicia, implementa, conclui ou encerra a FOUND-0013.

## Rollback

Antes do commit, restaurar explicitamente apenas os seis arquivos da PR
preparatória. Após commit ou push, criar commit de revert ou fechar a PR, sem
reescrever histórico nem usar force push. Após eventual integração, reverter o
commit integrado em branch dedicada, regenerar as duas projeções pelos writers
canônicos, validar e abrir PR de rollback.
