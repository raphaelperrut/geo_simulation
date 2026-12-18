# Sprint 1.10 — Composição, publicação, preview, histórico e undo/redo

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0489, GEO-1601, GEO-1603, GEO-1604, GEO-1605, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2201
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Fluxo de revisão e reversibilidade completo no MVP.

## Contexto de produto

### Persona

Usuário editor / revisor de resultado

### História de usuário

Como usuário, quero revisar o resultado, comparar antes/depois, aceitar ou descartar, desfazer/refazer e manter histórico visual.

### Contexto

A IA pode errar. O usuário precisa controle humano e reversibilidade antes de publicar uma edição.

### Caso de uso

Sistema gera preview; usuário compara com slider, aceita; depois usa undo e redo sem reexecutar IA.

## Escopo de execução

Implementar MaskCompositor, publicação de overlay, preview antes de aceitar, validação de imagem, pilha de histórico, undo/redo e slider antes/depois.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0489](../issues/GEO-0489.md) | BACKEND + FRONTEND | Cenário | Gerir cenários e salvar e carregar base, vista e referências das camadas aceitas. |
| [GEO-1601](../issues/GEO-1601.md) | INTEGRAL | MaskCompositor | compõe output com original, respeita alpha, feather e preserva fora da máscara. |
| [GEO-1603](../issues/GEO-1603.md) | INTEGRAL | Publicar overlay tiles | tiles criados, storage, tileset registrado e UI recarrega. |
| [GEO-1604](../issues/GEO-1604.md) | INTEGRAL | Preview antes de aceitar | antes/depois, slider, aceitar, descartar e gerar variação. |
| [GEO-1605](../issues/GEO-1605.md) | INTEGRAL | Output image validator | rejeita imagem corrompida, HTML/JSON de erro recebido como imagem, dimensão inesperada e output vazio. |
| [GEO-1701](../issues/GEO-1701.md) | INTEGRAL | Pilha de histórico | ordem, active/inactive, parent edit, redo stack e testes. |
| [GEO-1702](../issues/GEO-1702.md) | INTEGRAL | Undo | desativa último overlay, UI atualiza, base intacta e audit log. |
| [GEO-1703](../issues/GEO-1703.md) | INTEGRAL | Redo | reativa overlay, mantém ordem e não reroda IA. |
| [GEO-1704](../issues/GEO-1704.md) | INTEGRAL | Histórico visual | lista de edições, engine, horário, ocultar e remover. |
| [GEO-2201](../issues/GEO-2201.md) | INTEGRAL | Slider antes/depois | comparação visual fluida e opacidade ajustável. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Editing`
- **Bounded Contexts envolvidos:** `Editing`, `Processing`, `Projects`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0489;GEO-1601;GEO-1603;GEO-1604;GEO-1605;GEO-1701;GEO-1702;GEO-1703;GEO-1704;GEO-2201

| Partição | Issues |
|---|---:|
| Editing | 8 |
| Processing | 1 |
| Projects | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/editing`, `/contexts/processing`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

OpenCV/NumPy, Rasterio, React, MapLibre/OpenLayers, PostgreSQL, MinIO/S3.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Image compositing, state management, histórico, UX de revisão, validação de artefatos.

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

- GEO-2201/GEO-1604 cobrem comparação e decisão de uma geração; componentes posteriores devem reutilizá-los.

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

## Sprint 1.10 — Composição, publicação, preview, histórico e undo/redo

*Feito:* Não feito  

*Issues relacionadas:* GEO-1601, GEO-1603, GEO-1604, GEO-1605, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2201  

*Persona:* Usuário editor / revisor de resultado  

*História de usuário:* Como usuário, quero revisar o resultado, comparar antes/depois, aceitar ou descartar, desfazer/refazer e manter histórico visual.  

*Contexto:* A IA pode errar. O usuário precisa controle humano e reversibilidade antes de publicar uma edição.  

*Caso de uso:* Sistema gera preview; usuário compara com slider, aceita; depois usa undo e redo sem reexecutar IA.  

*Tarefa:* Implementar MaskCompositor, publicação de overlay, preview antes de aceitar, validação de imagem, pilha de histórico, undo/redo e slider antes/depois.  


*Issues detalhadas:*


- **GEO-1601 — MaskCompositor:** compõe output com original, respeita alpha, feather e preserva fora da máscara.

- **GEO-1603 — Publicar overlay tiles:** tiles criados, storage, tileset registrado e UI recarrega.

- **GEO-1604 — Preview antes de aceitar:** antes/depois, slider, aceitar, descartar e gerar variação.

- **GEO-1605 — Output image validator:** rejeita imagem corrompida, HTML/JSON de erro recebido como imagem, dimensão inesperada e output vazio.

- **GEO-1701 — Pilha de histórico:** ordem, active/inactive, parent edit, redo stack e testes.

- **GEO-1702 — Undo:** desativa último overlay, UI atualiza, base intacta e audit log.

- **GEO-1703 — Redo:** reativa overlay, mantém ordem e não reroda IA.

- **GEO-1704 — Histórico visual:** lista de edições, engine, horário, ocultar e remover.

- **GEO-2201 — Slider antes/depois:** comparação visual fluida e opacidade ajustável.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Fluxo de revisão e reversibilidade completo no MVP.  

*Skills:* Image compositing, state management, histórico, UX de revisão, validação de artefatos.  

*Tecnologias:* OpenCV/NumPy, Rasterio, React, MapLibre/OpenLayers, PostgreSQL, MinIO/S3.  

*Arquivos/destinos:* `/packages/raster-core/compositor`, `/apps/web/src/features/history`, `/apps/web/src/features/compare`, `/apps/api/routes/overlays.py`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md`](../../10-audit/phase-f-reviews/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md)
- **Ocorrências revisadas:** `10`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
