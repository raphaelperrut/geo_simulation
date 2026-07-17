# FOUND-0036 — Materializar Template Lifecycle Contract

## Estado documental

- **Status de implementação:** `NOT_STARTED`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir estados, aprovação, compilação e depreciação.

## Dependências

FOUND-0035

## Referências obrigatórias

- **ADRs:** ADR-027
- **Contratos:** `05-contracts/TEMPLATE_CONTRACT.md`, `05-contracts/TEMPLATE_LIFECYCLE.md`

## Entregáveis mínimos

- [ ] artefato técnico/documental versionado;
- [ ] ownership e fronteiras explícitos;
- [ ] testes ou validações automatizadas adequadas ao escopo;
- [ ] exemplos válidos e inválidos quando houver contrato;
- [ ] riscos, lacunas, migration e rollback registrados;
- [ ] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [ ] não inventa requisito de produto ainda não aprovado na Fase B;
- [ ] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [ ] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [ ] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Catalog`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Editing`, `AI`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** EditCase, Template
- **Regra de ownership:** Catálogo e ciclo de vida de casos e templates.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/catalog/domain`, `/contexts/catalog/application`, `/contexts/catalog/adapters`, `/contexts/catalog/contracts-public`, `/contexts/catalog/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Catalog` | write owner e invariantes da issue | `/contexts/catalog` | contrato/evento publicado |
| `Editing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/editing` | ID opaco, snapshot ou evento versionado |
| `AI` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/ai` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->

## Especificação normativa — Fase E

- O conteúdo do template foi separado em `05-contracts/TEMPLATE_CONTRACT.md`; estados e gates permanecem em `05-contracts/TEMPLATE_LIFECYCLE.md`.
- Template Contract define slots, fragments, herança simples, composição determinística, hints, outputs, policy, compiler e golden fixtures.
- A especificação está `APPROVED`; compiler e lifecycle funcional permanecem `NOT_STARTED`.

## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [ ] aplicar Template Compatibility Policy e Sensitive Template Governance;
- [ ] versionar breaking changes;
- [ ] compilar slots/fragments com herança simples, composição determinística e golden PromptBundle;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0036@A0.3` | `IMPLEMENTATION_OWNER` | Definir estados, aprovação, compilação e depreciação. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0035`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0036.md`](../file-plans/FOUND-0036.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Template Lifecycle Contract” e no objetivo: Definir estados, aprovação, compilação e depreciação. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Template Lifecycle Contract” e no objetivo: Definir estados, aprovação, compilação e depreciação. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Template Lifecycle Contract” e no objetivo: Definir estados, aprovação, compilação e depreciação. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Template Lifecycle Contract” e no objetivo: Definir estados, aprovação, compilação e depreciação. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Template Lifecycle Contract” e no objetivo: Definir estados, aprovação, compilação e depreciação. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0036.md`](../test-plans/FOUND-0036.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0036/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0036.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0036.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Data/Migration Owner + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `NOT_STARTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
