# FOUND-0039 — Materializar Routing Contract

## Estado documental

- **Status de implementação:** `NOT_STARTED`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.3
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir seleção determinística, rejected candidates e fallback.

## Dependências

FOUND-0037, FOUND-0038

## Referências obrigatórias

- **ADRs:** ADR-030
- **Contratos:** `05-contracts/ROUTING.md`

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
- **Bounded Context primário:** `AI`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `Processing`, `Catalog`
- **Classificação:** `bounded_context`
- **Aggregates/conceitos:** AIBackend, Capability, RoutingPolicy, ModelManifest
- **Regra de ownership:** Modelos, capacidades e roteamento de IA.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/ai/domain`, `/contexts/ai/application`, `/contexts/ai/adapters`, `/contexts/ai/contracts-public`, `/contexts/ai/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `AI` | write owner e invariantes da issue | `/contexts/ai` | contrato/evento publicado |
| `Processing` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/processing` | ID opaco, snapshot ou evento versionado |
| `Catalog` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/catalog` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [ ] roteamento determinístico e auditável;
- [ ] mostrar backend efetivo e limitar fallback;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0039@A0.3` | `IMPLEMENTATION_OWNER` | Definir seleção determinística, rejected candidates e fallback. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0037`, `FOUND-0038`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.3<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0039.md`](../file-plans/FOUND-0039.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |
| IA | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Materializar Routing Contract” e no objetivo: Definir seleção determinística, rejected candidates e fallback. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0039.md`](../test-plans/FOUND-0039.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0039/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0039.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0039.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + AI/ML reviewer não autor.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `NOT_STARTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Emenda arquitetural — ADR-081

Router admite separadamente planner, segmentador e editor. Qwen só executa após
todos os contratos e artefatos intermediários válidos; fallback nunca é
silencioso. Status/evidência histórica não são alterados.
