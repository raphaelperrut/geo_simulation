# Sprint 0.3 — Fundação, arquitetura, contexto e documentação estrutural a ser seguida

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 0
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0002, GEO-0003, GEO-0005, ADRs obrigatórios, bounded contexts
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Emenda normativa — Fase A revalidada

> Nenhuma feature inicia enquanto os ADRs bloqueantes, os 15 contratos arquiteturais núcleo vigentes e seus schemas não estiverem aprovados e validados.

## Resultado do sprint

Base arquitetural clara, usada como referência obrigatória para todos os sprints seguintes.

## Contexto de produto

### Persona

Arquiteto de software / tech lead

### História de usuário

Como tech lead, quero documentar arquitetura, contexto de domínio, limites entre módulos e regras de implementação para que o projeto não vire um monólito difí…

### Contexto

O roadmap original define DDD, ports/adapters, base imutável, overlay reversível, API-first e separação entre real/sintético. Essas regras precisam virar docum…

### Caso de uso

Um desenvolvedor consulta a documentação e entende onde implementar domínio, adapters, serviços, testes, rotas, workers e artefatos sem acoplar UI, banco e IA.

## Escopo de execução

Criar documentação de arquitetura, bounded contexts, regras de dependência, ADRs iniciais, padrão de commits, padrão de testes e protocolo de execução por sprint.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0002](../issues/GEO-0002.md) | INTEGRAL | Documentar DDD e bounded contexts | - `docs/architecture/ddd.md` criado;; bounded contexts definidos;; ports/adapters listados;; regra de dependência do domínio documentada. |
| [GEO-0003](../issues/GEO-0003.md) | INTEGRAL | Criar ADRs iniciais | - ADR para mapa frontend;; ADR para stack backend;; ADR para política do Google Satellite;; ADR para storage;; ADR para fila;; ADR para bac… |
| [GEO-0005](../issues/GEO-0005.md) | INTEGRAL | ADR API-first e clientes | documentar que o backend/API é produto central; UI web é cliente principal; clientes externos são consumidores da API; cliente GIS é opcion… |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `PLATFORM` — não é Bounded Context
- **Bounded Contexts envolvidos:** Nenhum; sprint transversal de plataforma
- **Escopo:** `PLATFORM`
- **Issues cross-context:** Nenhuma

| Partição | Issues |
|---|---:|
| PLATFORM | 3 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/platform`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Markdown, ADRs, Mermaid opcional, Python packaging, TypeScript project references, tooling de lint.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

DDD, arquitetura hexagonal, documentação técnica, ADRs, governança de engenharia.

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

- GEO-0005 é conformance da decisão API-first já registrada; não criar ADR concorrente.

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

## Sprint 0.3 — Fundação, arquitetura, contexto e documentação estrutural a ser seguida

*Feito:* Não feito  

*Issues relacionadas:* GEO-0002, GEO-0003, GEO-0005, ADRs obrigatórios, bounded contexts  

*Persona:* Arquiteto de software / tech lead  

*História de usuário:* Como tech lead, quero documentar arquitetura, contexto de domínio, limites entre módulos e regras de implementação para que o projeto não vire um monólito difí…  

*Contexto:* O roadmap original define DDD, ports/adapters, base imutável, overlay reversível, API-first e separação entre real/sintético. Essas regras precisam virar docum…  

*Caso de uso:* Um desenvolvedor consulta a documentação e entende onde implementar domínio, adapters, serviços, testes, rotas, workers e artefatos sem acoplar UI, banco e IA.  

*Tarefa:* Criar documentação de arquitetura, bounded contexts, regras de dependência, ADRs iniciais, padrão de commits, padrão de testes e protocolo de execução por sprint.  


*Issues detalhadas:*


- **GEO-0002 — Documentar DDD e bounded contexts:** - `docs/architecture/ddd.md` criado;; bounded contexts definidos;; ports/adapters listados;; regra de dependência do domínio documentada.

- **GEO-0003 — Criar ADRs iniciais:** - ADR para mapa frontend;; ADR para stack backend;; ADR para política do Google Satellite;; ADR para storage;; ADR para fila;; ADR para bac…

- **GEO-0005 — ADR API-first e clientes:** documentar que o backend/API é produto central; UI web é cliente principal; clientes externos são consumidores da API; cliente GIS é opcion…


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Base arquitetural clara, usada como referência obrigatória para todos os sprints seguintes.  

*Skills:* DDD, arquitetura hexagonal, documentação técnica, ADRs, governança de engenharia.  

*Tecnologias:* Markdown, ADRs, Mermaid opcional, Python packaging, TypeScript project references, tooling de lint.  

*Arquivos/destinos:* `/docs/architecture/ddd.md`, `/docs/adr/`, `/docs/engineering/sprint_protocol.md`, `/docs/engineering/coding_rules.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


# Fase 1 — MVP

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md`](../../10-audit/phase-f-reviews/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
