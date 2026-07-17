# Sprint 1.3 — Frontend base, mapa e painel de camadas

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0301, GEO-0302, GEO-0303, GEO-0304, GEO-0305
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Primeira UI navegável e conectada à API, pronta para receber ferramentas de seleção.

## Contexto de produto

### Persona

Usuário geoespacial / analista GIS

### História de usuário

Como analista, quero abrir o SaaS, visualizar mapa, trocar camada base e ver minhas camadas para iniciar uma edição geoespacial.

### Contexto

A experiência começa pelo mapa. O usuário precisa navegar, entender escala/coordenadas e gerenciar camadas antes de editar.

### Caso de uso

Usuário cria projeto, abre mapa, visualiza Google Satellite como referência e adiciona fonte WMS/WMTS/XYZ customizada.

## Escopo de execução

Criar app web, layout principal, mapa, camada base configurável, painel de camadas, troca de fontes e estados de erro amigáveis.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0301](../issues/GEO-0301.md) | INTEGRAL | Criar app web | app abre, layout principal, painel lateral e área de mapa. |
| [GEO-0302](../issues/GEO-0302.md) | INTEGRAL | Integrar mapa | pan/zoom, escala, coordenadas do cursor e troca de camada. |
| [GEO-0303](../issues/GEO-0303.md) | INTEGRAL | Adicionar Google Satellite como camada padrão | aparece como fonte padrão, usa adapter configurável, chaves/tokens por environment variables e badge de uso sujeito a termos. |
| [GEO-0304](../issues/GEO-0304.md) | INTEGRAL | Adicionar WMS/WMTS/XYZ customizado | cadastro, renderização, headers/tokens opcionais e erro amigável. |
| [GEO-0305](../issues/GEO-0305.md) | INTEGRAL | Painel de camadas | lista base layers, overlays, liga/desliga, opacidade e ordem. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Projects`
- **Bounded Contexts envolvidos:** `Catalog`, `Projects`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-0302;GEO-0303;GEO-0304;GEO-0305

| Partição | Issues |
|---|---:|
| Catalog | 2 |
| PLATFORM | 1 |
| Projects | 2 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/catalog`, `/contexts/projects`, `/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Next.js, React, TypeScript, MapLibre GL JS ou OpenLayers, TanStack Query, Zustand/Redux Toolkit.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Frontend GIS, React, estado de UI, integração API, UX técnica.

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

- Google Satellite é referência `VIEW_ONLY`; disponibilidade visual não habilita captura, inferência, derivação ou exportação.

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

## Sprint 1.3 — Frontend base, mapa e painel de camadas

*Feito:* Não feito  

*Issues relacionadas:* GEO-0301, GEO-0302, GEO-0303, GEO-0304, GEO-0305  

*Persona:* Usuário geoespacial / analista GIS  

*História de usuário:* Como analista, quero abrir o SaaS, visualizar mapa, trocar camada base e ver minhas camadas para iniciar uma edição geoespacial.  

*Contexto:* A experiência começa pelo mapa. O usuário precisa navegar, entender escala/coordenadas e gerenciar camadas antes de editar.  

*Caso de uso:* Usuário cria projeto, abre mapa, visualiza Google Satellite como referência e adiciona fonte WMS/WMTS/XYZ customizada.  

*Tarefa:* Criar app web, layout principal, mapa, camada base configurável, painel de camadas, troca de fontes e estados de erro amigáveis.  


*Issues detalhadas:*


- **GEO-0301 — Criar app web:** app abre, layout principal, painel lateral e área de mapa.

- **GEO-0302 — Integrar mapa:** pan/zoom, escala, coordenadas do cursor e troca de camada.

- **GEO-0303 — Adicionar Google Satellite como camada padrão:** aparece como fonte padrão, usa adapter configurável, chaves/tokens por environment variables e badge de uso sujeito a termos.

- **GEO-0304 — Adicionar WMS/WMTS/XYZ customizado:** cadastro, renderização, headers/tokens opcionais e erro amigável.

- **GEO-0305 — Painel de camadas:** lista base layers, overlays, liga/desliga, opacidade e ordem.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Primeira UI navegável e conectada à API, pronta para receber ferramentas de seleção.  

*Skills:* Frontend GIS, React, estado de UI, integração API, UX técnica.  

*Tecnologias:* Next.js, React, TypeScript, MapLibre GL JS ou OpenLayers, TanStack Query, Zustand/Redux Toolkit.  

*Arquivos/destinos:* `/apps/web`, `/apps/web/src/features/map`, `/apps/web/src/features/layers`, `/apps/web/src/api`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md`](../../10-audit/phase-f-reviews/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
