# Plano de testes e critérios — FOUND-0003

- **Issue:** Materializar bounded contexts e owners
- **Status de execução:** `PASS_AUTHOR_SECOND_REMEDIATION / THIRD_REVIEW_PENDING`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; os estados `PASS` abaixo refletem execução factual do writer e não substituem review independente nem merge.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0003-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `PASS` |
| `AC-FOUND-0003-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `PASS` |
| `AC-FOUND-0003-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `PASS` |
| `AC-FOUND-0003-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `PASS` |
| `AC-FOUND-0003-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `EXECUTED_CHANGES_REQUIRED / REREVIEW_PENDING` |
| `AC-FOUND-0003-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0003@A0.1` | `IMPLEMENTATION_OWNER` | Mapear módulos, tabelas, eventos e responsáveis por contexto. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Evidência consolidada

Por decisão explícita do Owner, todos os critérios desta ocorrência usam
somente `/10-audit/evidence/FOUND-0003/A0.1/review.json`. O bundle contém uma
entrada individualizada por `criterion_id`, método, oráculo, resultado e
limitação. Nenhum arquivo deve ser criado em
`/10-audit/evidence/FOUND-0003/gates/`.

## Asserções documentais específicas

Estas asserções auxiliam os seis critérios canônicos e não os substituem.

| ID | Oráculo | Estado |
|---|---|---|
| `DDD-01` | exatamente os dez contextos canônicos estão materializados | `PASS` |
| `DDD-02` | nenhum contexto extra foi introduzido | `PASS` |
| `DDD-03` | todo contexto possui responsabilidade clara | `PASS` |
| `DDD-04` | owners técnico e documental são explícitos sem colaborador fictício | `PASS` |
| `DDD-05` | paths possuem contexto primário ou classificação transversal | `PASS` |
| `DDD-06` | não há owner primário conflitante | `PASS` |
| `DDD-07` | dependências permitidas e proibidas estão explícitas | `PASS` |
| `DDD-08` | relações cross-context preservam primary context e participants | `PASS` |
| `DDD-09` | `PLATFORM` não é Bounded Context | `PASS` |
| `DDD-10` | Shared Kernel possui owner, boundary e regra de mudança | `PASS` |
| `DDD-11` | ADR-041 e Fase C permanecem autoridades | `PASS` |
| `DDD-12` | nenhum enforcement da FOUND-0002 foi antecipado | `PASS` |
| `DDD-13` | nenhum skeleton funcional da FOUND-0005 foi antecipado | `PASS` |
| `DDD-14` | nenhum escopo da FOUND-0009/0010 foi antecipado | `PASS` |
| `DDD-15` | `DDD-15A` executável: todos os roots ativos/materializados resolvem no filesystem; `DDD-15B` documental: nenhuma fonte normativa aplicável afirma como materializado um path inexistente, salvo classificação explícita `PLANNED_NOT_CREATED` | `PASS_BY_WRITER` |
| `DDD-16` | somente paths autorizados possuem diff | `PASS` |

## Remediação do review da PR #38

| Finding | Severidade | Correção do writer | Oráculo | Estado |
|---|---|---|---|---|
| `F-01` | `HIGH` | registry ativo e `MONOREPO_LAYOUT.md` reconciliados; `/tests/system/` somente `PLANNED_NOT_CREATED`, sem criação física | `DDD-15A` filesystem + `DDD-15B` inspeção normativa | `RESOLVED_BY_WRITER_SECOND_REMEDIATION` |
| `F-02` | `MEDIUM` | ADR-041 registrada como autoridade vigente; ADR-013 somente histórica/superseded | ADR-041 e matrizes da Fase C | `VERIFIED_RESOLVED_BY_REREVIEW` |
| `F-03` | `MEDIUM` | linha temporal separa pre-commit `8661242 = 0/3`, candidato `9cada2a = 0/4` e pre-commit atual `9cada2a = 0/4` | comandos `git rev-list` com operands e cutoff explícitos | `RESOLVED_BY_WRITER_SECOND_REMEDIATION` |
| `F-04` | `LOW` | CI documentada por head/cutoff e delegada ao check rollup da PR para estado atual | PR #38 e `statusCheckRollup` | `VERIFIED_RESOLVED_BY_REREVIEW` |

`RESOLVED_BY_WRITER_SECOND_REMEDIATION` não equivale a validação independente.
Os reviews dos heads `8661242` e `9cada2a` permanecem `CHANGES_REQUIRED`; o
novo candidato aguarda terceiro review.

`DDD-15A` é uma verificação executável de filesystem. `DDD-15B` é inspeção
documental nesta FOUND; não constitui enforcement arquitetural automatizado.
Enforcement ampliado continua deferido às ocorrências próprias.
