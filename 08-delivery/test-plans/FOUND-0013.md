# Plano de testes e critérios — FOUND-0013

- **Issue:** Atualizar AGENTS e context packs para A0
- **Status de execução:** `IN_PROGRESS` — checks writer executados; review
  independente pendente e `format-check` vermelho por falha preexistente
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Evidência agregada:** `/10-audit/evidence/FOUND-0013/A0.1/review.json` (`EXISTS`)
- **Regra:** resultados abaixo são factuais; check não executado não é `PASS`,
  waiver não é `PASS` e self-review não satisfaz `GATE-05`.

## Comandos aplicáveis existentes

O `Makefile` não possui targets `test` ou `contracts`. Os seletores
materializados foram executados pelos scripts reais:

- `corepack pnpm@11.15.0 run format-check`;
- `corepack pnpm@11.15.0 run lint`;
- `corepack pnpm@11.15.0 run typecheck`;
- `corepack pnpm@11.15.0 run doctor`;
- `.venv/Scripts/python.exe -m unittest discover -s 10-audit/tests -p test_*.py -v`;
- `.venv/Scripts/python.exe 10-audit/sync_contract_registry.py --check`;
- `.venv/Scripts/python.exe 10-audit/validate_phase_f.py`;
- `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py --update`;
- `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py --check`.

Validadores A–E que escrevem projeções fora do file plan são reproduzidos em
cópia temporária isolada. O validator G reinvoca F e é executado sobre a
worktree autorizada com inspeção do diff.

## Testes documentais específicos

| ID | Oráculo | Resultado |
|---|---|---|
| `AG-01..10` | raiz, links, autoridade, quatro modos, fail-closed, ausência de estado transitório e de requisito inventado | `PASS 10/10` |
| `CP-01..16` | composição de packs, casos ausentes/stale, ADR/contrato, sprint/superfície, M/C/O, PLATFORM e FOUND-0003 | `PASS 16/16` |
| `GV-01..08` | branch/worktree, writer, colisões, path set, ausência de runtime/promoção e rollback | `PASS 8/8` |

Total específico: `34/34 PASS`.

## Validadores e toolchain

| Check | Exit code | Resultado |
|---|---:|---|
| suíte `10-audit/tests` | `0` | `PASS 57/57` |
| contract registry `--check` | `0` | `PASS` |
| Phase F writer | `0` | `PASS`, `1885` file rows, `1588` critérios, `errors=[]`; projeção byte-idêntica antes da mudança administrativa final |
| lint | `0` | `PASS` |
| typecheck | `0` | `PASS` |
| doctor | `0` | `PASS 81/81` |
| format-check | `1` | `PREEXISTING_TOOLCHAIN_FAILURE`, somente `tools/toolchain/fixtures/valid.ts` |

A falha CRLF é preexistente, está fora do diff, tem blob preservado e não é
marcada `PASS` nem corrigida por esta issue. Nenhuma falha adicional foi
observada.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Evidência agregada | Estado writer |
|---|---|---|---|---|---|
| `AC-FOUND-0013-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B | diff limitado ao objetivo/ADRs e zero path funcional | `review.json#/criteria/AC-FOUND-0013-GATE-01` | `PASS` |
| `AC-FOUND-0013-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis | invariantes preservados; escopo documental sem dado de produto | `review.json#/criteria/AC-FOUND-0013-GATE-02` | `PASS` |
| `AC-FOUND-0013-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner | ownership, collision preflight, DDD e validators aprovados | `review.json#/criteria/AC-FOUND-0013-GATE-03` | `PASS` |
| `AC-FOUND-0013-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam | testes, lint, typecheck, doctor e validators factuais; format-check separado | `review.json#/criteria/AC-FOUND-0013-GATE-04` | `IN_PROGRESS` — `PREEXISTING_TOOLCHAIN_FAILURE` |
| `AC-FOUND-0013-GATE-05` | `ISSUE_GATE` | revisão independente concluída | aprovação de reviewer independente sem blocker | `review.json#/criteria/AC-FOUND-0013-GATE-05` | `NOT_EXECUTED` |
| `AC-FOUND-0013-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff | bundle com ids, comandos, exit codes, hashes, lineage, riscos e rollback | `review.json#/criteria/AC-FOUND-0013-GATE-06` | `PASS` |

`PHASE_F_CRITERIA_TEST_MATRIX.csv` permanece sem diff: seu schema e validator
modelam a matriz planejada com `execution_status=NOT_EXECUTED` e
`review_status=MAPPED_NOT_RUN` para todas as 1.588 linhas; resultados factuais
da ocorrência vivem neste test plan e no bundle agregado.

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0013@A0.1` | `IMPLEMENTATION_OWNER` | Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos. | YES |

## Review e promoção

- `CODEX_AUTHOR_SELF_REVIEW`: `PASS`; não satisfaz `GATE-05`;
- `CODEX_REVIEW`: `NOT_EXECUTED` em sessão separada;
- `OWNER_REVIEW`: `NOT_EXECUTED`;
- `HUMAN_INDEPENDENT_REVIEW`: `NOT_EXECUTED`;
- `GATE-05`: `NOT_EXECUTED`;
- issue, A0.1, A0_EXIT, piloto e produção: não promovidos.

## Limitações e rollback

As regras são controles documentais, não enforcement remoto. Review separado
deve reproduzir os 34 casos, validar links e conferir o head completo. Antes da
integração, reverter somente os commits desta branch. Depois da integração,
usar branch dedicada e `git revert`, restaurar somente as linhas autorizadas,
regenerar as projeções e validar; nunca usar force push ou apagar evidência.
