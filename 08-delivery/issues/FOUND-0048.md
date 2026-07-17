# FOUND-0048 — Definir baseline de segurança e segredos

## Estado documental

- **Status de implementação:** `NOT_STARTED`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Especificar secret management, mínimos privilégios e hardening.

## Dependências

FOUND-0001

## Referências obrigatórias

- **ADRs:** ADR-036
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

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
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** Nenhum
- **Classificação:** `platform_security`
- **Aggregates/conceitos:** SecurityBaseline
- **Regra de ownership:** Segurança e supply chain são capacidades de plataforma.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`, `/platform/observability`, `/platform/security`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture`, `/platform/observability`, `/platform/security` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0048@A0.4` | `IMPLEMENTATION_OWNER` | Especificar secret management, mínimos privilégios e hardening. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0048.md`](../file-plans/FOUND-0048.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir baseline de segurança e segredos” e no objetivo: Especificar secret management, mínimos privilégios e hardening. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir baseline de segurança e segredos” e no objetivo: Especificar secret management, mínimos privilégios e hardening. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir baseline de segurança e segredos” e no objetivo: Especificar secret management, mínimos privilégios e hardening. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir baseline de segurança e segredos” e no objetivo: Especificar secret management, mínimos privilégios e hardening. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir baseline de segurança e segredos” e no objetivo: Especificar secret management, mínimos privilégios e hardening. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0048.md`](../test-plans/FOUND-0048.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0048/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0048.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0048.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Security/Legal + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `NOT_STARTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
