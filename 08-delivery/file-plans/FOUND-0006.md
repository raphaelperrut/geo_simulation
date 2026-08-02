# Plano de arquivos — FOUND-0006

- **Issue / ocorrência:** `FOUND-0006` / `FOUND-0006@A0.1`.
- **Owner primário:** `PLATFORM`.
- **Status:** `FILE_PLAN_REMEDIATED / PLANNED_NOT_IMPLEMENTED`.
- **Baseline da remediação:** `001171074649c6605cff3085e12315c1d2588e9a`.
- **Modo futuro:** `AUTHORIZED_PATHS_ONLY / SINGLE_WRITER / FAIL_CLOSED`.
- **Regra:** as linhas abaixo autorizam apenas uma implementação futura; não
  declaram os arquivos planejados como criados nem runtime iniciado.

## Fronteira aprovada

A implementação futura fica limitada a boundaries, manifesto, registry,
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

Mudança fora dessas oito linhas exige parada, análise de impacto, novo file
plan, teste e justificativa, além de `OWNER_APPROVAL_REQUIRED` antes de escrita.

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

## Evidência e review futuros

O único bundle será `/10-audit/evidence/FOUND-0006/A0.1/review.json`. Ele deverá
separar os seis gates, comandos, timestamps, ambiente, exit codes, hashes,
lineage, arquivos, findings, autoria, automação, Codex review, decisão do Owner,
waiver e `HUMAN_INDEPENDENT_REVIEW`.

Em modo single-owner, `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED` até revisão por
humano elegível. Codex review, Owner review e waiver não podem promover GATE-05
a `PASS`.

## Rollback futuro

Antes da integração, reverter somente os arquivos autorizados da branch
dedicada. Depois da integração, usar branch e PR próprios com `git revert`,
preservar evidence histórica e regenerar projeções apenas pelos writers
canônicos. Nenhum rollback pode editar manualmente `/05-contracts/`, apagar
lineage ou reintroduzir o YAML superseded.
