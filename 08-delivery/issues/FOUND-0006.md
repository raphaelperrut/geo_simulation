# FOUND-0006 — Centralizar contratos compartilhados

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#43](https://github.com/raphaelperrut/geo_simulation/pull/43), [#44](https://github.com/raphaelperrut/geo_simulation/pull/44).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação material:** `FINAL_ASSURANCE_COMPLETE / OWNER_APPROVED_FOR_INTEGRATION`
- **Estado do planejamento original:** `COMPLETED_DOCUMENTALLY / SUPERSEDED_BEFORE_IMPLEMENTATION`
- **Estado da remediação do file plan:** `MERGED_IN_BASELINE_C24734E`
- **Estado remoto observado do Project em 2026-08-01:** `In progress` — compatível com trabalho administrativo ativo; não declara implementação material iniciada
- **Etapa:** A0 — Fundação arquitetural
- **Sprint / ocorrência:** `A0.1` / `FOUND-0006@A0.1`
- **Fonte:** Fase A consolidada, Fase B aprovada e decisões explícitas do Owner `OD-FOUND-0006-01..14`
- **Autoridade:** ADR-037, contratos públicos vigentes, matrizes canônicas e decisões do Owner registradas nesta remediação

## Objetivo remediado

Definir boundaries contratuais executáveis, manifesto central, registro de
source/owner/versão/projeção e sincronização determinística entre fontes
producer-owned e a projeção documental, sem implementar OpenAPI, clientes,
geradores, SDKs, endpoints ou publicação de package.

## Fronteira vinculante FOUND-0006 × FOUND-0051

### FOUND-0006 entrega

- boundaries contratuais executáveis;
- manifesto central e política de source-of-truth;
- ownership, versão, formato, status, consumers e projeção;
- validações de ownership, duplicidade, inversão source/projection e drift;
- sincronização determinística e falha fechada;
- documentação, testes e evidência administrativa em bundle único.

### FOUND-0006 não entrega

- endpoints, OpenAPI concreto ou placeholder;
- clientes TypeScript/Python, SDK ou integração funcional com frontend;
- gerador ou compatibility checker de API;
- package npm/Python/publicável;
- schemas funcionais novos, códigos concretos de erro ou payloads concretos de eventos.

OpenAPI, compatibilidade e geração de clientes pertencem principalmente à
`FOUND-0051`. Códigos executáveis de erro permanecem destinados à `FOUND-0044`;
payloads e semântica de contratos concretos permanecem com as futuras issues
produtoras.

## Decisões do Owner aplicadas

- `OD-FOUND-0006-01`: escopo reduzido a boundaries, manifesto, registry,
  sincronização, política, testes e evidência administrativa.
- `OD-FOUND-0006-02`: reutilizar exclusivamente `/platform/contracts-kernel/`;
  nenhum package genérico paralelo.
- `OD-FOUND-0006-03`: sources canônicos em
  `/contexts/<context>/contracts-public/` e
  `/platform/contracts-kernel/contracts-public/`; `/05-contracts/` é projeção
  derivada e não recebe edição manual.
- `OD-FOUND-0006-04`: OpenAPI futuro deriva da borda FastAPI; nenhuma decisão
  de endpoint, Pydantic, FastAPI ou gerador nesta issue.
- `OD-FOUND-0006-05`: envelope/convenções de erro pertencem a `PLATFORM`;
  códigos concretos pertencem ao produtor; exceptions internas não são
  contratos públicos.
- `OD-FOUND-0006-06`: envelope de eventos pertence ao kernel; payload, tipo e
  semântica pertencem ao produtor; evento interno não é automaticamente evento
  de integração.
- `OD-FOUND-0006-07`: `platform/contracts-kernel` é package arquitetural e
  superfície governada, não package distribuível.
- `OD-FOUND-0006-08`: evidência futura única em
  `/10-audit/evidence/FOUND-0006/A0.1/review.json`.
- `OD-FOUND-0006-09`: autoria, automação, Codex review, decisão do Owner,
  waiver e revisão humana independente são estados distintos; waiver nunca é
  `PASS`.
- `OD-FOUND-0006-10`: as cinco duplicatas da matriz C ficam fora do escopo e
  exigem follow-up próprio.
- `OD-FOUND-0006-11`: o file plan futuro inclui seis projeções administrativas
  e totaliza quatorze paths, sem ampliar a implementação técnica.
- `OD-FOUND-0006-12`: Ruff lint, Ruff format-check e mypy devem executar
  diretamente sobre registry e teste, como `LOCAL_REQUIRED` não coberto pela CI.
- `OD-FOUND-0006-13`: RR-003 é reconhecido como não bloqueante e não autoriza
  reescrita do histórico.
- `OD-FOUND-0006-14`: enquanto não existir writer versionado, os quatro CSVs
  canônicos usam manutenção manual controlada, limitada às chaves da
  FOUND-0006; os validators permanecem os oráculos.

## Findings e correção factual de handoff

- `RR-001 — BLOCKER`: `RESOLVED_IN_PLANNING` pelo file plan de 14 paths,
  transição explícita `PLANNED_NOT_CREATED → EXISTS` e reconciliação atômica
  dos quatro CSVs e dois JSONs administrativos.
- `RR-002 — HIGH`: `RESOLVED_IN_PLANNING` por três comandos Python diretos e
  pinados, classificados `LOCAL_REQUIRED / NOT_COVERED_BY_CURRENT_CI`; checks
  globais são apenas complementares.
- `RR-003 — LOW`: `ACKNOWLEDGED_NON_BLOCKING`; o commit
  `d0bdd1dd52f795a304e50c37313f686b69f20541` restaurou os dois marcadores da
  Fase C e também refinou a descrição do slice, dentro da boundary aprovada,
  sem alterar file plan nem iniciar implementação. Correção histórica é
  `NOT_REQUIRED`; futuras correções de parser devem manter delta estritamente
  mecânico sempre que possível.
- **Relatório da tentativa bloqueada:** `CORRECTION_REQUIRED`. RR-001 e RR-002
  permaneceram abertos naquela execução, nenhum arquivo foi modificado e a
  declaração correta era que a remediação havia sido bloqueada antes da escrita.
- **Correção nominal RR-N001:**
  `FOUND_0006_REVIEW_FINDINGS_FIX_BLOCKED_PROJECTION_CHAIN`. A execução original
  foi bloqueada antes de qualquer escrita enquanto `RR-001` e `RR-002` ainda
  estavam abertos. Nenhum arquivo havia sido modificado, e a declaração final
  contraditória daquela execução estava incorreta. A correção factual foi
  registrada posteriormente, sem reescrita de histórico. `RR-N001=RESOLVED`.

## Dependências

- **Normativa:** `FOUND-0001` — satisfeita na baseline reconciliada.
- **Gate de sprint:** `A0.1<-ENTRY`.
- **Derivadas da Fase F:** nenhuma adicional.

## Referências obrigatórias

- **ADR:** ADR-037.
- **Contratos:** `05-contracts/API.md`, `05-contracts/ERRORS.md`,
  `05-contracts/EVENTS.md`.
- **Autoridades de source:** `05-contracts/README.md` e
  `03-architecture/MONOREPO_LAYOUT.md`.
- **Planos:** `08-delivery/file-plans/FOUND-0006.md` e
  `08-delivery/test-plans/FOUND-0006.md`.

## Entregáveis mínimos da implementação

- [x] manifesto central versionado com 120 entradas producer-owned;
- [x] ownership, boundaries e source-of-truth explícitos;
- [x] sincronização determinística com detecção de drift e falha fechada;
- [x] testes positivos e negativos do manifesto e do registry;
- [x] validações locais e projeções administrativas reconciliadas;
- [x] evidence bundle único, handoff e rollback finalizados.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão humana independente concluída — `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED` e
  `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem classificação `PASS`;
- [x] evidências anexadas ao handoff.

<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Bounded Context primário:** `N/A`.
- **Escopo transversal:** `PLATFORM` — explicitamente não é Bounded Context.
- **Bounded Contexts impactados:** nenhum com write ownership de negócio.
- **Classificação:** `cross_context_foundation`.
- **Conceito:** `ArchitecturePolicy` / contract governance.
- **Regra de ownership:** cada producer context conserva ownership semântico;
  o kernel possui apenas convenções, envelopes e primitives transversais.
- **Integração:** consumidores usam contratos publicados; domínio/aplicação não
  importam internals de outro contexto.
- **Destinos normativos:** `/platform/contracts-kernel/` e o
  registry administrativo em `/10-audit/`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | boundary, manifesto, registry, sincronização, ownership, detecção de drift, testes e evidence bundle sem write ownership de negócio | `/platform/contracts-kernel/`; `/10-audit/` |

### Follow-up fora do escopo

As duplicatas `IDENTITY_PUBLIC.md`, `PROJECTS_PUBLIC.md`, `EDITING_PUBLIC.md`,
`SEGMENTATION_PUBLIC.md` e `ANALYSIS_PUBLIC.md` em
`10-audit/PHASE_C_CONTRACT_CONTEXT_MATRIX.csv` permanecem inalteradas e devem
ser tratadas por ocorrência própria. A FOUND-0006 não as corrige incidentalmente.

<!-- PHASE_C_DDD_END -->

## Definition of Done

A issue somente pode ser marcada `DONE` após implementação futura integrada,
evidência factual e gates aplicáveis. A remediação do planejamento não inicia
runtime, não encerra a issue e não promove A0, piloto ou produção.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada e remediada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Implementação material |
|---|---|---|---:|---|
| `FOUND-0006@A0.1` | `IMPLEMENTATION_OWNER` | Manifesto, boundaries, registry, sincronização, testes e evidência administrativa. | YES | `OWNER_APPROVED_FOR_INTEGRATION` |

### Dependências

- **Dependência normativa:** `FOUND-0001`, satisfeita na baseline.
- **Dependências derivadas da Fase F:** nenhuma adicional.
- **Gate do sprint:** `A0.1<-ENTRY`.

### Arquivos

- **File plan path-exact:** [`../file-plans/FOUND-0006.md`](../file-plans/FOUND-0006.md).
- **Estado:** manifesto, teste do registry, evidence bundle e projeções
  administrativas foram materializados, reconciliados e validados.
- **Cobertura:** `14` paths exatos — oito paths de fonte/entrega/técnica e seis
  projeções administrativas; nenhuma autorização implícita.
- **Mudança fora do plano:** exige `OWNER_APPROVAL_REQUIRED` antes da escrita.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | governa boundary e source-of-truth, sem criar OpenAPI, endpoint, modelo ou cliente |
| Banco | `N/A` | nenhuma migration, schema ou persistência |
| Frontend | `N/A` | nenhum cliente ou integração funcional |
| Geo | `N/A` | nenhum contrato geoespacial funcional novo |
| IA | `N/A` | nenhum contrato de modelo ou runtime novo |

### Testes

- **Test plan reconciliado:** [`../test-plans/FOUND-0006.md`](../test-plans/FOUND-0006.md).
- **Critérios canônicos:** `6` (`0` requisitos funcionais + `6` issue gates),
  preservados literalmente.
- **Estado:** `FINAL_ASSURANCE_COMPLETE`; registry `120/120`, suíte focada
  `20` descobertos (`19` executados e `1` skip ambiental de symlink), audit
  tests `77` descobertos (`76` executados e o mesmo skip), dependências `59/59`,
  checks diretos e globais, Fase F e Final Readiness passaram. `GATE-01..04=PASS`,
  `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` e `GATE-06=PASS`.

### Artefatos

- **Evidence bundle factual único:**
  `/10-audit/evidence/FOUND-0006/A0.1/review.json`, com resultados separados por
  `criterion_id`.
- **Manifesto:** `/platform/contracts-kernel/contracts-manifest.json`.
- **Registry:** `/10-audit/sync_contract_registry.py`.

### Critérios

- a fonte canônica permanece
  `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`;
- os seis textos canônicos não foram reescritos;
- PASS, FAIL e NOT_EXECUTED são definidos no test plan por `criterion_id`;
- waiver nunca é `PASS`.

### Review

- `CODEX_REVIEW=EXECUTED` e `CODEX_REREVIEW=EXECUTED` em sessão separada do writer;
- `HUMAN_INDEPENDENT_REVIEW=NOT_EXECUTED`;
- `OWNER_DECISION=APPROVE_IMPLEMENTATION_INTEGRATION`;
- `WAIVER_STATUS=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` e
  `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`;
- o waiver não equivale a revisão humana independente nem a `PASS`; a re-review
  encerrou os dois findings `HIGH`, mantendo `BLOCKER=0` e `HIGH=0`.

### Estado administrativo

- **Planejamento original:** concluído documentalmente, porém substituído antes
  de implementação.
- **File plan:** implementação reconciliada nos 14 paths autorizados e aprovada
  pelo Owner para integração.
- **Project remoto:** `In progress`, sem mutação nesta sessão.
- **Implementação material:** `FINAL_ASSURANCE_COMPLETE / OWNER_APPROVED_FOR_INTEGRATION`;
  nenhum OpenAPI, endpoint, cliente, SDK, gerador ou package publicável foi
  criado. `GATE-01..04` e `GATE-06` estão em `PASS`; `GATE-05` permanece waiver,
  nunca `PASS`.

<!-- PHASE_F_REVIEW_END -->
