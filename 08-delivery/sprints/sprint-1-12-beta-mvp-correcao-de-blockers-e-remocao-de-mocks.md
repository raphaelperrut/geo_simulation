# Sprint 1.12 — Beta MVP, correção de blockers e remoção de mocks

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

MVP validado e tecnicamente limpo para evoluir ao SaaS operacional.

## Contexto de produto

### Persona

Gestor de produto / equipe de validação beta

### História de usuário

Como equipe do projeto, quero validar o MVP com usuários reais e remover dependências simuladas antes de avançar para produto operacional.

### Contexto

O MVP deve ser validado cedo. Antes de expandir recursos, é necessário corrigir blockers e impedir que mocks sejam confundidos com fluxo real.

### Caso de uso

Usuários selecionados executam tarefas de edição com dados licenciados; equipe coleta feedback e corrige falhas críticas.

## Escopo de execução

Preparar ambiente beta, roteiro de validação, coleta de feedback, correção de blockers, inventário e bloqueio de mocks/fakes.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-3001](../issues/GEO-3001.md) | INTEGRAL | Ambiente beta | deploy estável, backup, monitoramento e rollback. |
| [GEO-3002](../issues/GEO-3002.md) | INTEGRAL | Tarefas de validação | Executar e registrar o roteiro beta ponta a ponta do MVP acumulado até 1.11, demonstrando edição real, segmentação mínima real, revisão, reversibilidade e publicação aplicáveis ao roteiro, e exportação básica rastreável. Nenhuma capability incluída nesse roteiro pode ser satisfeita por mock, fake ou fixture em substituição à implementação real. Vetorização, Analysis e analytics avançado são OUT_OF_SCOPE_FOR_BETA_1_12. |
| [GEO-3003](../issues/GEO-3003.md) | INTEGRAL | Feedback UX | eventos de uso, entrevistas, pontos de atrito e backlog priorizado. |
| [GEO-3004](../issues/GEO-3004.md) | INTEGRAL | Correção de blockers | bugs críticos resolvidos e fluxos ajustados. |
| [GEO-3101](../issues/GEO-3101.md) | INTEGRAL | Inventariar mocks/stubs/fixtures | lista completa, proprietário, motivo e plano de remoção. |
| [GEO-3102](../issues/GEO-3102.md) | INTEGRAL | Substituir por integrações reais | Compor e inicializar, nos pontos de integração API/worker aplicáveis, as integrações de IA, storage, banco, tiles e exportação pertencentes ao MVP acumulado até 1.11, utilizando configuração real e adapters/ports ligados às implementações reais disponíveis. Demonstrar o wiring e a inicialização sem substituição dessas integrações por mocks, fakes ou fixtures. Analysis é OUT_OF_SCOPE_FOR_BETA_1_12; a existência de sua interface ou contrato não comprova cálculo executado. |
| [GEO-3103](../issues/GEO-3103.md) | INTEGRAL | Bloquear mocks em produção | feature flag impede mock em prod, CI detecta adapter fake e ambiente prod falha se mock habilitado. |
| [GEO-3104](../issues/GEO-3104.md) | INTEGRAL | Revisar modularização | sem god services, funções pequenas, adapters isolados e domínio limpo. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `PLATFORM` — não é Bounded Context
- **Bounded Contexts envolvidos:** Nenhum; sprint transversal de plataforma
- **Escopo:** `PLATFORM`
- **Issues cross-context:** Nenhuma

| Partição | Issues |
|---|---:|
| PLATFORM | 8 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/platform`, `/infra`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

CI/CD, feature flags, pytest, logs, ambientes staging/beta, issue tracker.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Gestão de beta, QA, hardening, engenharia reversível, dívida técnica.

## Validação obrigatória

```bash
make lint && make test && make doctor
```

## Regra de passagem

testar, documentar, commitar e garantir rollback antes do próximo sprint.

## Instruções ao Tech Lead

Antes de abrir tarefas de implementação:

- [ ] confirmar o escopo literal de cada issue e sua cobertura integral/parcial;
- [ ] identificar dependências reais no código e nos contratos, sem inferir requisitos novos;
- [ ] atribuir ownership de arquivos para evitar conflitos entre agentes;
- [ ] definir testes e evidências para cada critério de aceite;
- [ ] registrar qualquer ambiguidade ou truncamento material como blocker de refinamento;
- [ ] planejar rollback e integração antes de iniciar execução paralela;
- [ ] não declarar o sprint concluído enquanto todas as issues e critérios aplicáveis não estiverem demonstrados.

## Emenda normativa — Fase B Requirements Review

- GEO-3103 cria o controle anti-mock; GEO-3105 posteriormente apenas revalida/endurece.

## Checklist de encerramento

- [ ] todas as issues do sprint possuem evidência verificável;
- [ ] critérios de aceite atendidos;
- [ ] lint, typecheck, testes e `doctor` aprovados;
- [ ] documentação e contratos afetados atualizados;
- [ ] artefatos, logs e metadados rastreáveis;
- [ ] revisão independente concluída;
- [ ] rollback demonstrado ou documentado;
- [ ] status do sprint atualizado somente após integração.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 1.12 — Beta MVP, correção de blockers e remoção de mocks

*Feito:* Não feito  

*Issues relacionadas:* GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104  

*Persona:* Gestor de produto / equipe de validação beta  

*História de usuário:* Como equipe do projeto, quero validar o MVP com usuários reais e remover dependências simuladas antes de avançar para produto operacional.  

*Contexto:* O MVP deve ser validado cedo. Antes de expandir recursos, é necessário corrigir blockers e impedir que mocks sejam confundidos com fluxo real.  

*Caso de uso:* Usuários selecionados executam tarefas de edição com dados licenciados; equipe coleta feedback e corrige falhas críticas.  

*Tarefa:* Preparar ambiente beta, roteiro de validação, coleta de feedback, correção de blockers, inventário e bloqueio de mocks/fakes.  


*Issues detalhadas:*


- **GEO-3001 — Ambiente beta:** deploy estável, backup, monitoramento e rollback.

- **GEO-3002 — Tarefas de validação:** Executar e registrar o roteiro beta ponta a ponta do MVP acumulado até 1.11, demonstrando edição real, segmentação mínima real, revisão, reversibilidade e publicação aplicáveis ao roteiro, e exportação básica rastreável. Nenhuma capability incluída nesse roteiro pode ser satisfeita por mock, fake ou fixture em substituição à implementação real. Vetorização, Analysis e analytics avançado são OUT_OF_SCOPE_FOR_BETA_1_12.

- **GEO-3003 — Feedback UX:** eventos de uso, entrevistas, pontos de atrito e backlog priorizado.

- **GEO-3004 — Correção de blockers:** bugs críticos resolvidos e fluxos ajustados.

- **GEO-3101 — Inventariar mocks/stubs/fixtures:** lista completa, proprietário, motivo e plano de remoção.

- **GEO-3102 — Substituir por integrações reais:** Compor e inicializar, nos pontos de integração API/worker aplicáveis, as integrações de IA, storage, banco, tiles e exportação pertencentes ao MVP acumulado até 1.11, utilizando configuração real e adapters/ports ligados às implementações reais disponíveis. Demonstrar o wiring e a inicialização sem substituição dessas integrações por mocks, fakes ou fixtures. Analysis é OUT_OF_SCOPE_FOR_BETA_1_12; a existência de sua interface ou contrato não comprova cálculo executado.

- **GEO-3103 — Bloquear mocks em produção:** feature flag impede mock em prod, CI detecta adapter fake e ambiente prod falha se mock habilitado.

- **GEO-3104 — Revisar modularização:** sem god services, funções pequenas, adapters isolados e domínio limpo.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* MVP validado e tecnicamente limpo para evoluir ao SaaS operacional.  

*Skills:* Gestão de beta, QA, hardening, engenharia reversível, dívida técnica.  

*Tecnologias:* CI/CD, feature flags, pytest, logs, ambientes staging/beta, issue tracker.  

*Arquivos/destinos:* `/docs/beta/validation_plan.md`, `/docs/engineering/mock_inventory.md`, `/infra/beta`, `/tests/e2e`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


# Fase 2 — SaaS operacional

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md`](../../10-audit/phase-f-reviews/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md)
- **Ocorrências revisadas:** `8`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->

<!-- PHASE_G_V2_GATE_START -->
## Emenda normativa — Fase G CTO Review revalidada v2

- A conclusão desta issue/sprint não autoriza automaticamente piloto ou produção.
- O `A0_EXIT` apenas permite ao Owner decidir o início do Sprint 0.1.
- `PILOT_LAUNCH` exige Sprint 1.12 e work packages mínimos em `PHASE_G_WORK_PACKAGES.csv` com evidência válida.
- `PRODUCTION` exige Sprint 3.5, todos os gates aplicáveis `PASS` e aprovação executiva.
- Evidência `NOT_EXECUTED`, `FAIL` ou `EXPIRED` mantém o gate bloqueado.
<!-- PHASE_G_V2_GATE_END -->

## Emenda Owner — escopo beta 1.12

Nenhuma capability incluída no escopo funcional declarado do beta pode ser falsamente satisfeita por mock, fake ou fixture em substituição à implementação real. Capabilities futuras fora desse escopo não bloqueiam o beta, não recebem implementação falsa nem PASS e permanecem explicitamente futuras.

Beta = MVP acumulado até 1.11. Vetorização, Analysis e analytics avançado são OUT_OF_SCOPE_FOR_BETA_1_12. Fixtures continuam válidas como dados de teste. Blockers fechados ou NO-GO explícito. Sprint Catalog e requirements baseline permanecem inalterados; ADVANCED não bloqueia MVP/RC.
