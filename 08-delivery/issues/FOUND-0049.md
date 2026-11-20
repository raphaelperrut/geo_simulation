# FOUND-0049 — Definir supply-chain gates e SBOM

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 59d27774227e
- **Revisão humana independente:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (ADR-084)
- **Expiração do waiver:** `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Fixar scanning, pinning, licença e resposta a CVE.

## Dependências

FOUND-0048

## Referências obrigatórias

- **ADRs:** ADR-036
- **Contratos:** `N/A` — política e ferramenta locais, sem contrato público próprio.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos de validação — fixtures sintéticas; contrato público `N/A`;
- [x] riscos, lacunas e rollback no handoff; migration `N/A`;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente — `WAIVED_BY_OWNER_SOLO_DEV` (ADR-084);
- [x] evidências anexadas ao handoff.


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

Por decisão do Owner, `DONE` registra a implementação da tarefa vmpipe 59d27774227e. Publicação e integração seguem os controles compensatórios do ADR-084 e o solo-review. A conclusão desta issue permanece restrita ao escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0049@A0.4` | `IMPLEMENTATION_OWNER` | Fixar scanning, pinning, licença e resposta a CVE. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0048`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0049.md`](../file-plans/FOUND-0049.md)
- **Estado:** política, gerador e testes materializados sob `/platform/security`. O alvo `make supply-chain` está no Makefile raiz; o workflow de CI fica deferido a issue própria.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir supply-chain gates e SBOM” e no objetivo: Fixar scanning, pinning, licença e resposta a CVE. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir supply-chain gates e SBOM” e no objetivo: Fixar scanning, pinning, licença e resposta a CVE. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir supply-chain gates e SBOM” e no objetivo: Fixar scanning, pinning, licença e resposta a CVE. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir supply-chain gates e SBOM” e no objetivo: Fixar scanning, pinning, licença e resposta a CVE. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir supply-chain gates e SBOM” e no objetivo: Fixar scanning, pinning, licença e resposta a CVE. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0049.md`](../test-plans/FOUND-0049.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Resultados:** [evidência e handoff](../../10-audit/evidence/FOUND-0049/A0.4/review.json).

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0049/A0.4/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0049.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0049.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Security/Legal.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` na tarefa vmpipe 59d27774227e. Revisão cruzada, aprovação do Owner e publicação seguem pelo vmpipe.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
