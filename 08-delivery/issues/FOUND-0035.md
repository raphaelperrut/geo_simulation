# FOUND-0035 — Materializar Edit Case Registry Contract

## Estado documental

- **Status de implementação:** `NOT_STARTED`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir schemas, capabilities, policies e gates por caso.

## Dependências

FOUND-0034

## Referências obrigatórias

- **ADRs:** ADR-026
- **Contratos:** `05-contracts/EDIT_CASE_REGISTRY.md`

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

- Edit Case Registry v2 define estado, ciclo de vida, workflow de governança, input/output profiles, template refs, validação, versionamento, rollback, artifacts e auditoria.
- A especificação está `APPROVED`; aggregate, migrations, API e eventos permanecem `NOT_STARTED`.

## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [ ] implementar ciclo DRAFT→EXPERIMENTAL→REVIEW→APPROVED→DEPRECATED→RETIRED;
- [ ] preservar versões e lineage;
- [ ] implementar workflow, evidências e rollback conforme Registry v2;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0035@A0.3` | `IMPLEMENTATION_OWNER` | Definir schemas, capabilities, policies e gates por caso. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0034`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0035.md`](../file-plans/FOUND-0035.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Edit Case Registry Contract” e no objetivo: Definir schemas, capabilities, policies e gates por caso. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Edit Case Registry Contract” e no objetivo: Definir schemas, capabilities, policies e gates por caso. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Edit Case Registry Contract” e no objetivo: Definir schemas, capabilities, policies e gates por caso. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Edit Case Registry Contract” e no objetivo: Definir schemas, capabilities, policies e gates por caso. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Edit Case Registry Contract” e no objetivo: Definir schemas, capabilities, policies e gates por caso. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0035.md`](../test-plans/FOUND-0035.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0035/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0035.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0035.md`;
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
