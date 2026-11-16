# FOUND-0015 — Definir schema base multi-tenant

## Estado documental

- **Status de implementação:** `DONE` — tarefa vmpipe 061600b5e840; validação de banco pendente e doctor NOT_PASS_ENVIRONMENT
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.2
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Projetar tenant, organization, membership e project scopes desde a primeira migration.

## Dependências

FOUND-0007

## Referências obrigatórias

- **ADRs:** ADR-014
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

Por decisão explícita do Owner nesta tarefa, DONE registra a implementação local com waiver; integração e gates pendentes não são inferidos. Conclusão desta issue não promove sprint ou produto.

## Critérios específicos da revalidação

- [ ] materializar Tenant, Organization, Principal, UserIdentity e OrganizationMembership; escopo de Project somente por project_id opaco (decisão do Owner de 2026-11-16);
- [ ] garantir tenant_id/organization_id desde a primeira migration;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0015@A0.2` | `IMPLEMENTATION_OWNER` | Projetar tenant, organization, membership e project scopes desde a primeira migration. | YES | `NOT_STARTED` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0007`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.2<-A0.1`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0015.md`](../file-plans/FOUND-0015.md)
- **Estado:** entidades Identity, migration SQL expand e contrato de IDs materializados; execução PostgreSQL não demonstrada.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir schema base multi-tenant” e no objetivo: Projetar tenant, organization, membership e project scopes desde a primeira migration. |
| Banco | `CONTRACT` | define ou altera contrato/política desta superfície sem declarar runtime concluído; decisão baseada em “Definir schema base multi-tenant” e no objetivo: Projetar tenant, organization, membership e project scopes desde a primeira migration. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir schema base multi-tenant” e no objetivo: Projetar tenant, organization, membership e project scopes desde a primeira migration. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir schema base multi-tenant” e no objetivo: Projetar tenant, organization, membership e project scopes desde a primeira migration. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir schema base multi-tenant” e no objetivo: Projetar tenant, organization, membership e project scopes desde a primeira migration. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0015.md`](../test-plans/FOUND-0015.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0015/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0015.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0015.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + Data/Migration Owner + Security/Legal.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe 061600b5e840; gates operacionais abaixo.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Premissas e decisões do Owner — tarefa vmpipe 061600b5e840

Decisões de 2026-11-16 00:20 e 00:39: somente Identity cria Tenant,
Organization, Principal, UserIdentity e OrganizationMembership. Project pertence
a Projects e nesta issue é apenas `project_id` opaco, sem FK nem aggregate.
A ampliação exata do file plan e da matriz F foi autorizada para materializar
entidades e migration; nenhuma escrita em contexts/projects.
Dependência FOUND-0007: concluída conforme informação do Owner (issue CLOSED /
Done, PR #45); issue #14 CLOSED/completed confirmada via GitHub nesta sessão; Project Done e PR #45 conforme informação do Owner. A divergência com o
sprint documental NOT_STARTED não foi tratada como bloqueio nem como promoção.

## Handoff — FOUND-0015@A0.2

- Identificação: issue #83; branch `vmpipe/061600b5e840`; base
  `c402f9c47dd2a170fb3c2088e7c05b229678df6d`; PR/commit de entrega a cargo do vmpipe.
- Writer: Codex; owner técnico Identity; correlation/lineage `vmpipe:061600b5e840`.
- Trabalho: registros runtime imutáveis, membership temporal, principal humano
  ou service_account e vínculo OIDC issuer/subject; contrato público de IDs,
  fixtures positiva/negativa e migration SQL aditiva, transacional.
- Fontes: IDENTITY_MODEL.md, TENANCY_AND_AUTHORIZATION.md, ADR-014/038/041.
- Arquivos: lista exata e hashes SHA-256 no evidence bundle
  `10-audit/evidence/FOUND-0015/A0.2/review.json`.
- Contrato: `found_0015_definir_schema_base_multi_tenant_persistence.json`, v1.0.0;
  contém apenas identificadores; não concede autorização. Contrato
  identity-public.schema.json existente permanece compatível.
- Banco: migration `migrations/identity/202611160039_identity_tenancy.sql`;
  FKs compostas tenant-scoped exclusivamente no schema identity. Tenant é raiz;
  Principal e UserIdentity são tenant-scoped; membership carrega organization_id
  obrigatório e project_id opcional. Nenhum Project local.
- Serviço: service_account é um tipo de Principal; credenciais, rotação e auditoria
  permanecem responsabilidade do provedor OIDC, sem armazenar segredos locais.
  Papéis persistidos não substituem capacidades nem policy checks da FOUND-0016.
- Evidências/comandos/ambiente/resultados por gate: review.json. GATE-04 não
  demonstrado integralmente: doctor NOT_PASS_ENVIRONMENT e teste PostgreSQL
  depende de psql + IDENTITY_TEST_DATABASE_URL de banco descartável vazio.
- HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION;
  expiração A0_1_EXIT, garantia reduzida; não é PASS nem revisão independente.
  Controles compensatórios: writer único, self-check registrado como tal,
  diff isolado, checks automáticos e gate de integração pelo Owner/vmpipe.
- Riscos/lacunas: ALTO — execução real da migration e integração no DAG Alembic
  ainda não demonstradas; SQL é artefato expand, não bootstrap de runner global.
  Não aplicar manualmente em ambiente compartilhado. Não há evidência de RLS,
  autorização runtime ou implantação; não constituem alegação desta entrega.
- Contagens: registro público 124 → 125 (um contrato); matriz F 2029 → 2042
  (cinco entregáveis + oito registros/configurações); DELIVERY 955 → 960,
  PHASE_F_ADMIN 797 → 805, EVIDENCE 277 e seis gates inalterados.
- Próximo responsável: Owner/vmpipe para review e integração; Data/Migration
  Owner para execução PostgreSQL e incorporação controlada no DAG Alembic.
- Rollback: antes da integração, reverter apenas o diff desta ocorrência.
  Após integração, branch dedicada e git revert revisado preservando evidência.
  Após aplicação SQL, manter tabelas/dados ao reverter aplicação; remoção exige
  plano expand/contract e backup/restore verificado, nunca DROP automático.
- Promoção: nenhuma; DONE registra implementação conforme decisão explícita
  do Owner, não declara CI verde, merge, saída A0 ou deploy.

### Resultado final dos checks

- Pytest completo: 242 passed, 2 skipped, 241 subtests passed.
- make lint/typecheck/test: PASS; architecture (88 testes), boundaries e
  roadmap (11 testes, um skip existente) passam.
- Governance A–G, registry --check e final-readiness --check: PASS documental.
- Ruff/format e mypy do domínio novo: PASS.
- Doctor: NOT_PASS_ENVIRONMENT, 81/82 checks; única falha
  lock:pnpm-official-offline. CI agregado permanece não verde.
- integration_database: um teste SKIPPED por ausência de psql/banco dedicado;
  exit 0 do seletor não demonstra integração real.
