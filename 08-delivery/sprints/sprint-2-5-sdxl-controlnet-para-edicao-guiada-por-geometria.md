# Sprint 2.5 — SDXL + ControlNet para edição guiada por geometria

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-1301, GEO-1302, GEO-1303, GEO-1304
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Guided Edit operacional para feições lineares e estruturais.

## Contexto de produto

### Persona

Usuário avançado / planejador visual

### História de usuário

Como usuário avançado, quero desenhar linhas, caminhos ou formas e usar isso para guiar a geração de vias, canais ou áreas pavimentadas.

### Contexto

Algumas edições dependem de geometria explícita. ControlNet permite condicionar a geração por scribble/line/canny/softedge.

### Caso de uso

Usuário desenha um path onde deseja uma estrada; sistema gera máscara/scribble, usa ControlNet e publica overlay.

## Escopo de execução

Criar adapter ComfyUI/SDXL, workflow parametrizável, Path Guided Edit, presets técnicos e validação outside-mask.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-1301](../issues/GEO-1301.md) | INTEGRAL | Adapter ComfyUI/SDXL | workflow parametrizável, sem edição manual de nós, input patch/mask/scribble e output rastreável. |
| [GEO-1302](../issues/GEO-1302.md) | INTEGRAL | Path Guided Edit | usuário desenha path, sistema gera scribble/mask, ControlNet usa scribble e resultado vira overlay. |
| [GEO-1303](../issues/GEO-1303.md) | INTEGRAL | Presets técnicos | via/estrada, canal, área pavimentada, borda/refine e generic line feature. |
| [GEO-1304](../issues/GEO-1304.md) | INTEGRAL | Validação outside-mask | compara fora da máscara, reprova vazamento alto e registra métrica. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Editing`
- **Bounded Contexts envolvidos:** `Editing`, `AI`, `Catalog`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-1301;GEO-1302;GEO-1303;GEO-1304

| Partição | Issues |
|---|---:|
| AI | 1 |
| Catalog | 1 |
| Editing | 2 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/editing`, `/contexts/ai`, `/contexts/catalog`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

SDXL Inpainting, ControlNet, ComfyUI API ou Diffusers, PyTorch, OpenCV.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Diffusion workflows, ControlNet, ComfyUI API, prompt/geometry conditioning, validação de máscara.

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

## Sprint 2.5 — SDXL + ControlNet para edição guiada por geometria

*Feito:* Não feito  

*Issues relacionadas:* GEO-1301, GEO-1302, GEO-1303, GEO-1304  

*Persona:* Usuário avançado / planejador visual  

*História de usuário:* Como usuário avançado, quero desenhar linhas, caminhos ou formas e usar isso para guiar a geração de vias, canais ou áreas pavimentadas.  

*Contexto:* Algumas edições dependem de geometria explícita. ControlNet permite condicionar a geração por scribble/line/canny/softedge.  

*Caso de uso:* Usuário desenha um path onde deseja uma estrada; sistema gera máscara/scribble, usa ControlNet e publica overlay.  

*Tarefa:* Criar adapter ComfyUI/SDXL, workflow parametrizável, Path Guided Edit, presets técnicos e validação outside-mask.  


*Issues detalhadas:*


- **GEO-1301 — Adapter ComfyUI/SDXL:** workflow parametrizável, sem edição manual de nós, input patch/mask/scribble e output rastreável.

- **GEO-1302 — Path Guided Edit:** usuário desenha path, sistema gera scribble/mask, ControlNet usa scribble e resultado vira overlay.

- **GEO-1303 — Presets técnicos:** via/estrada, canal, área pavimentada, borda/refine e generic line feature.

- **GEO-1304 — Validação outside-mask:** compara fora da máscara, reprova vazamento alto e registra métrica.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Guided Edit operacional para feições lineares e estruturais.  

*Skills:* Diffusion workflows, ControlNet, ComfyUI API, prompt/geometry conditioning, validação de máscara.  

*Tecnologias:* SDXL Inpainting, ControlNet, ComfyUI API ou Diffusers, PyTorch, OpenCV.  

*Arquivos/destinos:* `/packages/ai-backends/sdxl_controlnet`, `/services/worker-gpu/comfyui_adapter.py`, `/docs/workflows/sdxl_controlnet.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md`](../../10-audit/phase-f-reviews/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md)
- **Ocorrências revisadas:** `4`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
