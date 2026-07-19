# FOUND-0001 — Materializar o layout normativo do monorepo

## Estado documental

- **Status de implementação:** `IN_PROGRESS`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Criar diretórios, manifests e ownership sem implementar funcionalidades de produto.

## Dependências

Nenhuma dependência fundacional explícita.

## Referências obrigatórias

- **ADRs:** ADR-011
- **Documentos arquiteturais:** `03-architecture/MONOREPO_LAYOUT.md`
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
- **Classificação:** `cross_context_foundation`
- **Aggregates/conceitos:** ArchitecturePolicy
- **Regra de ownership:** Estrutura e gates que governam todos os contextos; não possui dados de negócio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0001@A0.1` | `IMPLEMENTATION_OWNER` | Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. | YES | `IN_PROGRESS` |

### Dependências

- **Dependências normativas da Fase B:** nenhuma explícita.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0001.md`](../file-plans/FOUND-0001.md)
- **Estado:** manifests e ownership estruturais da raiz foram materializados; nenhum runtime ou diretório vazio foi criado. A issue permanece `IN_PROGRESS`, pendente de evidência completa, reviews, PR, CI e merge. Setup, doctor e toolchain executável pertencem à FOUND-0008.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0001.md`](../test-plans/FOUND-0001.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0001/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0001.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0001.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `IN_PROGRESS`; implementação e evidência técnica verificadas, sem promoção da issue para `DONE`.
- **Governança temporária A0.1:** `CODEX_REVIEW=COMPLETED`; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, com assurance reduzida e sem equivalência a `PASS` humano independente.
- **Review do Owner:** ainda sujeito a review e deferred re-review conforme `09-status/gates/A0_1_SOLO_REVIEW_GOVERNANCE_2026-07-18.md`.
- **Expiração do waiver:** `A0_1_EXIT`; não se estende automaticamente a A0.2, piloto ou produção.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** o waiver temporário não declara revisão humana independente; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
