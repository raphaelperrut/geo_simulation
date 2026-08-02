# Plano de arquivos — FOUND-0006

- **Issue / ocorrência:** `FOUND-0006` / `FOUND-0006@A0.1`.
- **Owner primário:** `PLATFORM`.
- **Status:** `FINAL_ASSURANCE_COMPLETE / OWNER_APPROVED_FOR_INTEGRATION / 14_PATHS_ONLY`.
- **Baseline da remediação:** `001171074649c6605cff3085e12315c1d2588e9a`.
- **Modo:** `AUTHORIZED_PATHS_ONLY / SINGLE_WRITER / FAIL_CLOSED`.
- **Regra:** as linhas abaixo autorizam esta implementação material. A
  existência factual dos três artefatos criados foi projetada como `EXISTS`
  após bundle, matriz e validators serem reconciliados atomicamente.

## Estado factual da implementação

- branch: `foundation/FOUND-0006-centralizar-contratos-implementation`;
- baseline: `c24734e710255d36228be8be531511993cbcec18`;
- manifesto e teste do registry: materializados nos paths autorizados;
- evidence bundle e projeções administrativas: reconciliados e validados;
- `LOCAL_REQUIRED` e `CURRENT_CI_COVERAGE=NOT_COVERED` preservados;
- `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED` e
  `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem promoção a `PASS`;
- nenhum OpenAPI, cliente, SDK, gerador, dependency manifest, lockfile ou
  workflow foi criado ou alterado.

## Fronteira aprovada

A implementação material ficou limitada a boundaries, manifesto, registry,
sincronização, testes e evidência administrativa no package arquitetural
`/platform/contracts-kernel/`. Contratos concretos continuam producer-owned em
`/contexts/<context>/contracts-public/`; envelopes e primitives transversais
ficam em `/platform/contracts-kernel/contracts-public/`; `/05-contracts/` é
projeção derivada, nunca fonte de edição manual.

## Ocorrência

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Manifesto, boundaries, registry, sincronização, testes e evidência administrativa. |

## Autorização futura path-exact

### FOUND-0006@A0.1

| Categoria | Operação | Caminho | Owner | Estado físico na baseline | Declara runtime? | Justificativa e teste principal |
|---|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0006.md` | PLATFORM | `EXISTS` | `DOCUMENT_ONLY` | reconciliar fronteira e estado; Phase F/Final Readiness |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0006.md` | PLATFORM | `EXISTS` | `DOCUMENT_ONLY` | preservar autorização path-exact; Phase F/Final Readiness |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0006.md` | QA | `EXISTS` | `DOCUMENT_ONLY` | manter oráculos e comandos reais; Phase F/Final Readiness |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0006/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | `NO` | bundle único com seis resultados; parse JSON e inspeção por `criterion_id` |
| `DELIVERY` | `MODIFY_EXISTING` | `/platform/contracts-kernel/README.md` | PLATFORM | `EXISTS` | `NO` | documentar package arquitetural, authorities, política e proibições; review e links |
| `DELIVERY` | `CREATE` | `/platform/contracts-kernel/contracts-manifest.json` | PLATFORM | `PLANNED_NOT_CREATED` | `NO` | manifesto central; validação JSON, schema/policy, unicidade e determinismo |
| `DELIVERY` | `MODIFY_EXISTING` | `/10-audit/sync_contract_registry.py` | PLATFORM | `EXISTS` | `NO` | validar manifesto, sources, projections e drift em fail-closed; unit tests e `--check` |
| `DELIVERY` | `CREATE` | `/10-audit/tests/test_sync_contract_registry.py` | QA | `PLANNED_NOT_CREATED` | `NO` | suíte canônica positiva/negativa do manifesto e registry; `unittest discover` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | `DOCUMENT_ONLY` | reconciliar as 14 linhas da ocorrência por manutenção manual controlada; Phase F |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | `DOCUMENT_ONLY` | preservar os seis critérios/oráculos canônicos e reconciliar o perfil de execução; Phase F |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | `DOCUMENT_ONLY` | reconciliar escopo e review da ocorrência sem alterar outra linha; Phase F |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | QA/Platform | `EXISTS` | `DOCUMENT_ONLY` | reconciliar review agregado da issue sem alteração lateral; Phase F |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | `DOCUMENT_ONLY` | projeção derivada pelo writer `validate_phase_f.py`; execução repetida e diff estável |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | `DOCUMENT_ONLY` | projeção derivada por `validate_final_readiness.py --update`; `--check` subsequente |

Mudança fora dessas quatorze linhas exige parada, análise de impacto, novo file
plan, teste e justificativa, além de `OWNER_APPROVAL_REQUIRED` antes de escrita.

## Cadeia administrativa e manutenção das projeções

O histórico Git e a toolchain vigente confirmam que os quatro CSVs são matrizes
canônicas versionadas sem writer materializado. Até existir writer aprovado,
`OD-FOUND-0006-14` autoriza `CONTROLLED_MANUAL_MATRIX_UPDATE`, sempre por chave
estável da FOUND-0006, com schema, header, ordenação, quoting, encoding e LF
preservados. Os validators são os oráculos; edição lateral é proibida.

| Projeção | Fonte canônica | Mecanismo | Condição, risco e rollback |
|---|---|---|---|
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | este file plan e existência física dos paths | manutenção manual restrita a `FOUND-0006@A0.1`; `validate_phase_f.py` valida | alterar somente ao mudar autorização/estado; risco de drift lateral; reverter exatamente as linhas `occurrence_id+path` |
| `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | matriz B e test plan da ocorrência | manutenção manual restrita a `AC-FOUND-0006-*`; `validate_phase_f.py` valida | preservar texto/oráculo da matriz B; alterar somente perfil/evidência projetados; reverter as seis linhas pelos `criterion_id` |
| `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | issue, file plan e test plan | manutenção manual da única linha `FOUND-0006@A0.1`; `validate_phase_f.py` valida | alterar somente escopo/review da ocorrência; reverter a linha exata |
| `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | issue e projeção da ocorrência | manutenção manual da única linha `FOUND-0006`; `validate_phase_f.py` valida | alterar somente review agregado da issue; reverter a linha exata |
| `/10-audit/phase-f-validation.json` | documentos e matrizes da Fase F | writer existente `validate_phase_f.py`; edição manual proibida | atualizar após os CSVs; repetir o validator e reverter o JSON junto da unidade administrativa |
| `/10-audit/final-readiness-validation.json` | projeções A–G e árvore factual | writer existente `validate_final_readiness.py --update`; edição manual proibida | atualizar após Phase F; exigir `--check` e reverter junto da unidade administrativa |

### Transição de existência futura

1. preservar `PLANNED_NOT_CREATED` durante o planejamento;
2. criar o manifesto, o teste do registry e o evidence bundle autorizados;
3. reconciliar manualmente somente as linhas da FOUND-0006 nos quatro CSVs;
4. mudar os três estados correspondentes para `EXISTS` conforme o schema;
5. executar o writer de `phase-f-validation.json`;
6. executar o writer de Final Readiness e depois `--check`;
7. executar todos os checks e provar que nenhuma outra ocorrência mudou.

A implementação não pode ser declarada pronta enquanto um artefato existente
continuar falsamente projetado como `PLANNED_NOT_CREATED`.

### Atomicidade futura

Artefatos técnicos, evidence bundle, quatro matrizes e dois JSONs formam uma
única reconciliação administrativa. A ordem obrigatória é implementar os
artefatos autorizados, produzir evidência factual, atualizar as quatro matrizes,
inspecionar o diff por chave, confirmar ausência de drift lateral, executar
Phase F, executar Final Readiness `--update` e `--check` e confirmar a árvore
coerente. Falha em qualquer parte impede PASS da Fase F.

## Conteúdo mínimo futuro do manifesto

Sem definir schemas funcionais novos, o manifesto deverá representar no mínimo:

- identificador estável e único;
- tipo de contrato validado;
- contexto produtor ou owner semântico válido;
- source path repo-relative normalizado e existente;
- projection path repo-relative, quando existente;
- versão e formato válidos;
- status governado;
- consumers autorizados;
- hash ou mecanismo equivalente quando aplicável;
- classificação explícita entre artefato manual e derivado.

## Obrigações futuras do registry

O checker deverá validar sources e owners existentes, IDs e paths únicos,
ausência de inversão source/projection, consistência manifesto↔sources e
sources↔`/05-contracts/`, paths normalizados e internos ao repositório,
ordenação determinística, drift byte a byte, proteção contra edição manual da
projeção e falha fechada.

## Paths removidos e superseded

| Path anterior | Classificação | Motivo |
|---|---|---|
| `/platform/contracts-kernel/api/found_0006_centralizar_contratos_compartilhados.yaml` | `SUPERSEDED_BEFORE_IMPLEMENTATION` | inexistente; YAML issue-specific não representa a arquitetura aprovada |

O path não será criado nem preservado.

## Paths explicitamente não autorizados

- `/package.json`, `/pnpm-lock.yaml`, `/pyproject.toml`, `/uv.lock` e
  `/tsconfig.base.json`;
- `/Makefile`;
- OpenAPI, endpoint, placeholder, modelo Pydantic, cliente, SDK ou gerador;
- novo workflow ou alteração preventiva de workflow;
- contratos producer-owned e schemas de domínio;
- `/05-contracts/` por edição manual;
- evidence files separados por gate.

## Integração administrativa inspecionada

- `.github/workflows/repository-governance.yml` já executa
  `python 10-audit/sync_contract_registry.py --check`; nenhuma alteração é
  necessária.
- `tools/toolchain/doctor.py`, `Makefile`, `package.json` e os checkers de
  dependency/modularity já materializam os gates solicitados; nenhuma alteração
  é necessária.
- nenhum path adicional foi demonstrado como necessário.

### Paths adicionais aguardando aprovação

`NONE`. Qualquer descoberta futura deve ser classificada
`OWNER_APPROVAL_REQUIRED` e interromper escrita até decisão explícita.

## Collision assessment

O preflight reconciliou open PRs, branches/worktrees e todas as linhas vigentes
da `PHASE_F_FILE_PLAN_MATRIX.csv`.

| Path futuro | Classificação | Resultado |
|---|---|---|
| `/08-delivery/issues/FOUND-0006.md` | `NO_COLLISION` | exclusivo da ocorrência |
| `/08-delivery/file-plans/FOUND-0006.md` | `NO_COLLISION` | exclusivo da ocorrência |
| `/08-delivery/test-plans/FOUND-0006.md` | `NO_COLLISION` | exclusivo da ocorrência |
| `/10-audit/evidence/FOUND-0006/A0.1/review.json` | `NO_COLLISION` | bundle exclusivo |
| `/platform/contracts-kernel/README.md` | `NO_COLLISION` | nenhuma outra ocorrência reserva o path |
| `/platform/contracts-kernel/contracts-manifest.json` | `NO_COLLISION` | nenhuma outra ocorrência reserva o path |
| `/10-audit/sync_contract_registry.py` | `NO_COLLISION` | nenhuma outra ocorrência reserva o path |
| `/10-audit/tests/test_sync_contract_registry.py` | `NO_COLLISION` | nenhuma outra ocorrência reserva o path |
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `SERIALIZE` | matriz central; delta manual limitado às linhas da ocorrência |
| `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | `SERIALIZE` | matriz central; delta manual limitado aos seis critérios |
| `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | `SERIALIZE` | matriz central; delta manual limitado à ocorrência |
| `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | `SERIALIZE` | matriz central; delta manual limitado à issue |
| `/10-audit/phase-f-validation.json` | `SERIALIZE` | projeção compartilhada atualizada somente pelo writer existente |
| `/10-audit/final-readiness-validation.json` | `SERIALIZE` | projeção compartilhada atualizada somente pelo writer existente |

O collision register canônico contém somente paths compartilhados por mais de
uma ocorrência. Portanto, `NO_COLLISION` é representado pela ausência de linha;
adicionar linhas sem colisão violaria o validator da Fase F. Se surgir overlap,
usar `SERIALIZE`, `OWNER_APPROVAL_REQUIRED` ou `BLOCKING_COLLISION` conforme o
preflight e somente então reconciliar o registro canônico.

## Duplicatas da matriz C — follow-up obrigatório

As duplicatas de `IDENTITY_PUBLIC.md`, `PROJECTS_PUBLIC.md`,
`EDITING_PUBLIC.md`, `SEGMENTATION_PUBLIC.md` e `ANALYSIS_PUBLIC.md` em
`10-audit/PHASE_C_CONTRACT_CONTEXT_MATRIX.csv` estão fora do escopo. Nenhuma
linha da matriz C é reservada ou alterada por este plano.

## Evidência e review

O único bundle é `/10-audit/evidence/FOUND-0006/A0.1/review.json`. Ele separa os
seis gates, comandos, timestamps, ambiente, exit codes, hashes,
lineage, arquivos, findings, autoria, automação, Codex review, decisão do Owner,
waiver e `HUMAN_INDEPENDENT_REVIEW`.

No fechamento single-owner A0.1, `CODEX_REVIEW=EXECUTED`,
`CODEX_REREVIEW=EXECUTED`, `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED`,
`OWNER_DECISION=APPROVE_IMPLEMENTATION_INTEGRATION` e
`WAIVER_STATUS=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`. O waiver aplica-se à
integração desta implementação, não equivale a revisão humana independente e
não promove `GATE-05` a `PASS`.

## Rollback futuro

Antes da integração, reverter somente os arquivos autorizados da branch
dedicada. Depois da integração, usar branch e PR próprios com `git revert`,
preservar evidence histórica e reconciliar projeções pelos mecanismos
autorizados. Nenhum rollback pode editar manualmente `/05-contracts/`, apagar
lineage ou reintroduzir o YAML superseded. Para os quatro CSVs sem writer,
rollback significa reversão exata das linhas da FOUND-0006 sob
`CONTROLLED_MANUAL_MATRIX_UPDATE`; os dois JSONs devem ser regenerados por seus
writers após a reversão.
