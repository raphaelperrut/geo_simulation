# FOUND-0043 — Materializar Quality Gate Contract

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.4
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Definir métricas, thresholds, evidências e overrides.

## Dependências

FOUND-0040

## Referências obrigatórias

- **ADRs:** ADR-032
- **Contratos:** `05-contracts/QUALITY_GATE.md`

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
- [x] lint/typecheck/test/doctor aplicáveis passam — `make lint`, `make typecheck`, `make test`, `pytest -m geo` e `pytest -m ai_conformance`;
- [ ] revisão independente — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` (ADR-084), expira em `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`, nunca `PASS`;
- [x] evidências anexadas ao handoff.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `Processing`
- **Escopo transversal:** `N/A`
- **Bounded Contexts impactados:** `AI`, `Storage`
- **Classificação:** `platform_application`
- **Aggregates/conceitos:** QualityGate, DiagnosticBundle, ExecutionTelemetry
- **Regra de ownership:** Qualidade e observabilidade da execução.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/contexts/processing/domain`, `/contexts/processing/application`, `/contexts/processing/adapters`, `/contexts/processing/contracts-public`, `/contexts/processing/tests`.

### Slices de implementação

| Slice | Responsabilidade | Destino | Integração |
|---|---|---|---|
| `Processing` | write owner e invariantes da issue | `/contexts/processing` | contrato/evento publicado |
| `AI` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/ai` | ID opaco, snapshot ou evento versionado |
| `Storage` | consumer/adapter ou colaboração; sem escrita no aggregate primário | `/contexts/storage` | ID opaco, snapshot ou evento versionado |

<!-- PHASE_C_DDD_END -->
## Definition of Done

Implementação `DONE` com os gates técnicos executados; revisão humana independente satisfeita pelo waiver do Owner, nunca como PASS. Publicação e integração são responsabilidade do vmpipe. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

## Critérios específicos da revalidação

- [x] separar métricas técnicas e semânticas — `category` é atributo de Metric (enum compartilhado);
- [x] incluir revisão humana cega e taxa de rejeição — `blind_human_score`/`rejection_rate` e `human_review_policy=BLIND_REQUIRED` (exige `evidence_required` não vazio), por referência ao schema compartilhado;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0043@A0.4` | `IMPLEMENTATION_OWNER` | Definir métricas, thresholds, evidências e overrides. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0040`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.4<-A0.2,A0.3`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0043.md`](../file-plans/FOUND-0043.md)
- **Estado:** contrato único, dataclasses frozen, fixtures e teste de conformidade materializados; paths exatos no file plan ampliado.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Quality Gate Contract” e no objetivo: Definir métricas, thresholds, evidências e overrides. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Quality Gate Contract” e no objetivo: Definir métricas, thresholds, evidências e overrides. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar Quality Gate Contract” e no objetivo: Definir métricas, thresholds, evidências e overrides. |
| Geo | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Materializar Quality Gate Contract” e no objetivo: Definir métricas, thresholds, evidências e overrides. |
| IA | `CONSUMER` | consome ou impacta esta superfície, mas não é seu write owner; decisão baseada em “Materializar Quality Gate Contract” e no objetivo: Definir métricas, thresholds, evidências e overrides. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0043.md`](../test-plans/FOUND-0043.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** resultados factuais por criterion_id no test plan e em `10-audit/evidence/FOUND-0043/A0.4/review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0043/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0043.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0043.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** exigência dispensada pelo Owner solo: `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV`; expiração `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE` — tarefa vmpipe afefb6dc7078.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

## Handoff — tarefa vmpipe afefb6dc7078

- Owner Processing; AI e Storage consumidores read-only. Sprint A0.4; ADR-032.
- Referência de publicação: tarefa vmpipe afefb6dc7078; PR e merge ainda não existem nesta entrega.
- Arquivos e operações: [file plan](../file-plans/FOUND-0043.md). Evidência por criterion_id: [review.json](../../10-audit/evidence/FOUND-0043/A0.4/review.json).
- Contrato único `found_0043_materializar_quality_gate_contract.json`: `$ref` ao `quality-gate.schema.json` (não alterado) + persistência (tenancy, lineage, version, timestamps), Evidence e Override vinculado a Evidence. Nenhum threshold numérico definido no contrato/domínio.
- Banco/migration: N/A. Rollback pré-integração: restaurar só o diff desta tarefa; pós-integração: git revert revisado.

<!-- PHASE_F_REVIEW_END -->
