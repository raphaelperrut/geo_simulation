# Sprint 2.1 — Canvas avançado, guidance split e referências visuais

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0306, GEO-0606, GEO-0702, GEO-0705, GEO-0706, GEO-0707, GEO-0708
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Edição guiada mais controlável e UX compatível com casos reais de simulação.

## Contexto de produto

### Persona

Usuário avançado / analista de simulação

### História de usuário

Como usuário avançado, quero guiar a edição com paths, rabiscos, setas, círculos e referências, sem que essas marcações contaminem o output final.

### Contexto

O plugin analisado reforçou a necessidade de separar imagem limpa e guidance. Isso aumenta controle sem sacrificar composição final.

### Caso de uso

Usuário desenha um caminho para uma nova via, adiciona imagem de referência e o sistema usa guidance apenas na inferência, mantendo output limpo.

## Escopo de execução

Completar canvas com path/scribble, pencil, seta, círculo, highlighter, clean_base/guidance split, reference assets, rasterização segura e action badges.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0306](../issues/GEO-0306.md) | INTEGRAL | Swipe antes/depois no mapa | usuário compara overlay e base por divisor arrastável no mapa, sem exportar imagem e sem alterar a pilha de camadas. |
| [GEO-0606](../issues/GEO-0606.md) | INTEGRAL | Action badges contextuais | após gerar overlay, o mapa mostra ações rápidas junto à ROI: Comparar, Vetorizar, Refinar, Desfazer, Exportar e Criar variação. |
| [GEO-0702](../issues/GEO-0702.md) | INTEGRAL | Path/scribble edit | linha, suavização, largura, buffer e geração de scribble. |
| [GEO-0705](../issues/GEO-0705.md) | INTEGRAL | Ferramentas de markup assistido | pencil/freehand, seta, círculo, highlighter, desfazer última marcação e limpar marcações. |
| [GEO-0706](../issues/GEO-0706.md) | INTEGRAL | Separação clean base/guidance | todo job com marcação salva `clean_base`, `guidance_markup` e `mask` como artefatos separados. |
| [GEO-0707](../issues/GEO-0707.md) | INTEGRAL | Reference assets na UI | usuário anexa imagem, crop ou camada renderizada como referência; miniaturas aparecem no painel; referências entram no job. |
| [GEO-0708](../issues/GEO-0708.md) | INTEGRAL | Rasterização segura de marcações | marcações vetoriais são rasterizadas somente na preparação do job, com alinhamento ao patch e sem contaminar a composição final. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Editing`
- **Bounded Contexts envolvidos:** `Editing`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0306;GEO-0606;GEO-0702;GEO-0705;GEO-0706;GEO-0707;GEO-0708

| Partição | Issues |
|---|---:|
| Editing | 7 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/editing`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

React, TypeScript, Konva.js/Fabric.js, Canvas/WebGL, Rasterio, S3/MinIO.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Canvas avançado, rasterização, UX de edição, asset management, separação de artefatos.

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

- GEO-0306 é swipe cartográfico reutilizável; não duplica a decisão de preview de 1.10.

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

## Sprint 2.1 — Canvas avançado, guidance split e referências visuais

*Feito:* Não feito  

*Issues relacionadas:* GEO-0306, GEO-0606, GEO-0702, GEO-0705, GEO-0706, GEO-0707, GEO-0708  

*Persona:* Usuário avançado / analista de simulação  

*História de usuário:* Como usuário avançado, quero guiar a edição com paths, rabiscos, setas, círculos e referências, sem que essas marcações contaminem o output final.  

*Contexto:* O plugin analisado reforçou a necessidade de separar imagem limpa e guidance. Isso aumenta controle sem sacrificar composição final.  

*Caso de uso:* Usuário desenha um caminho para uma nova via, adiciona imagem de referência e o sistema usa guidance apenas na inferência, mantendo output limpo.  

*Tarefa:* Completar canvas com path/scribble, pencil, seta, círculo, highlighter, clean_base/guidance split, reference assets, rasterização segura e action badges.  


*Issues detalhadas:*


- **GEO-0306 — Swipe antes/depois no mapa:** usuário compara overlay e base por divisor arrastável no mapa, sem exportar imagem e sem alterar a pilha de camadas.

- **GEO-0606 — Action badges contextuais:** após gerar overlay, o mapa mostra ações rápidas junto à ROI: Comparar, Vetorizar, Refinar, Desfazer, Exportar e Criar variação.

- **GEO-0702 — Path/scribble edit:** linha, suavização, largura, buffer e geração de scribble.

- **GEO-0705 — Ferramentas de markup assistido:** pencil/freehand, seta, círculo, highlighter, desfazer última marcação e limpar marcações.

- **GEO-0706 — Separação clean base/guidance:** todo job com marcação salva `clean_base`, `guidance_markup` e `mask` como artefatos separados.

- **GEO-0707 — Reference assets na UI:** usuário anexa imagem, crop ou camada renderizada como referência; miniaturas aparecem no painel; referências entram no job.

- **GEO-0708 — Rasterização segura de marcações:** marcações vetoriais são rasterizadas somente na preparação do job, com alinhamento ao patch e sem contaminar a composição final.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Edição guiada mais controlável e UX compatível com casos reais de simulação.  

*Skills:* Canvas avançado, rasterização, UX de edição, asset management, separação de artefatos.  

*Tecnologias:* React, TypeScript, Konva.js/Fabric.js, Canvas/WebGL, Rasterio, S3/MinIO.  

*Arquivos/destinos:* `/apps/web/src/features/edit-canvas`, `/apps/web/src/features/reference-assets`, `/packages/raster-core/guidance`, `/apps/api/routes/reference_assets.py`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md`](../../10-audit/phase-f-reviews/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md)
- **Ocorrências revisadas:** `7`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
