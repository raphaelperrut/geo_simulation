# FOUND-0016 — Definir autorização contextual server-side

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 143ff3252da3; CONTRACT ONLY; HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION, expiração A0_1_EXIT
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Especificar policy checks e matriz papel×escopo×capacidade.

## Dependências

FOUND-0015

## Referências obrigatórias

- **ADRs:** ADR-007, ADR-015
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato;
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente — waiver do Owner, nunca PASS;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Identity`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Projects`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** Organization, Membership, AuthorizationPolicy
- **Regra de ownership:** Tenancy e autorização pertencem ao contexto Identity.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/identity/domain`, `/contexts/identity/application`, `/contexts/identity/adapters`, `/contexts/identity/contracts-public`, `/contexts/identity/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Identity` | write owner e invariantes da issue | `/contexts/identity` | contrato/evento publicado |
| `Projects` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/projects` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Por decisão explícita do Owner nesta tarefa, `DONE` registra a implementação; publicação e integração ficam a cargo do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0016@A0.2` | `IMPLEMENTATION_OWNER` | Especificar policy checks e matriz papel×escopo×capacidade. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0015`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0016.md`](../file-plans/FOUND-0016.md)
- **Estado:** artefatos CONTRACT e testes existem; runtime de autenticação/API não é declarado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir autorização contextual server-side” e no objetivo: Especificar policy checks e matriz papel×escopo×capacidade. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir autorização contextual server-side” e no objetivo: Especificar policy checks e matriz papel×escopo×capacidade. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir autorização contextual server-side” e no objetivo: Especificar policy checks e matriz papel×escopo×capacidade. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir autorização contextual server-side” e no objetivo: Especificar policy checks e matriz papel×escopo×capacidade. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir autorização contextual server-side” e no objetivo: Especificar policy checks e matriz papel×escopo×capacidade. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0016.md`](../test-plans/FOUND-0016.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** execução factual registrada no review.json; doctor permanece com falha de ambiente, sem CI verde.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0016/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0016.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0016.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + API Contract Owner + Security/Legal + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 143ff3252da3; CONTRACT ONLY.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION por decisão explícita nesta tarefa; expira A0_1_EXIT, não equivale a PASS. BLOCKER/HIGH impede integração.

<!-- PHASE_F_REVIEW_END -->

## Handoff — tarefa vmpipe 143ff3252da3

Writer: Codex/vmpipe; owner: Identity; ocorrência FOUND-0016@A0.2.
Dependência: FOUND-0015, precedente integrado PR #323 conforme Owner.
ADRs: ADR-007 e ADR-015. Contratos novos: policy/decisão de Identity v1,
sem mudança de API runtime, banco, frontend, Geo ou IA. Migration/FK: N/A.
Arquivos exatos, hashes SHA-256, ambiente, comandos e resultados: review.json
em `10-audit/evidence/FOUND-0016/A0.2/`; gates no diretório irmão `gates`.
A matriz é imutável; união mínima sem hierarquia; deny precede allow.
FastAPI/OIDC e ProviderPolicy/quota/export são obrigações externas, sem integração
runtime nesta entrega. A UI não concede autoridade. Nenhum registry de AI é criado.
Revisão humana: HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION;
expira em A0_1_EXIT; nunca PASS. Controles compensatórios: self-check, testes
negativos, diff isolado e gates de CI; garantia reduzida por desenvolvedor solo.
Próximo responsável: Owner/vmpipe para publicação e solo-review; sem promoção de sprint.
Rollback: antes da integração, reverter somente o diff isolado; depois, git revert
em branch dedicada e revisada, preservando evidência. Sem efeitos em dados.

Solo-review: CODEX_REVIEW=NOT_EXECUTED_IN_SEPARATE_SESSION; OWNER_REVIEW=NOT_EXECUTED; deferred Owner re-review pendente na publicação. Self-check não é review independente. A0_EXIT=NOT_EXECUTED; piloto/produção não autorizados.
