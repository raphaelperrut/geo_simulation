# Sprint 2.3 — SAM 3 e SAMGeo para seleção inteligente

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0801, GEO-0802, GEO-0803, GEO-0804, GEO-0805
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Seleção inteligente integrada ao fluxo de edição e vetorização.

## Contexto de produto

### Persona

Analista GIS / usuário que precisa selecionar feições rapidamente

### História de usuário

Como usuário, quero selecionar objetos por clique, caixa, texto ou exemplo para reduzir trabalho manual de máscara.

### Contexto

A seleção inteligente é diferencial do SaaS, mas deve preservar alinhamento geoespacial e revisão humana.

### Caso de uso

Usuário escreve “edificações” ou clica em uma estrutura; sistema propõe máscaras candidatas e permite revisar/aceitar.

## Escopo de execução

Implementar SegmentationService, SAM 3 por ponto/box/texto/exemplar e ponte SAMGeo para máscara georreferenciada/export vetorial.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0801](../issues/GEO-0801.md) | INTEGRAL | SegmentationService | interface única, recebe patch, retorna máscaras e não depende da UI. |
| [GEO-0802](../issues/GEO-0802.md) | INTEGRAL | SAM 3 por ponto/box | ponto positivo, negativo, box, máscaras candidatas e seleção pelo usuário. |
| [GEO-0803](../issues/GEO-0803.md) | INTEGRAL | SAM 3 por texto/conceito | prompt textual, instâncias, filtros por confiança/área e seleção múltipla. |
| [GEO-0804](../issues/GEO-0804.md) | INTEGRAL | SAM 3 por exemplar | crop exemplar, busca similar, retorno de máscaras e revisão. |
| [GEO-0805](../issues/GEO-0805.md) | INTEGRAL | SAMGeo | máscara pixel→geo, export GeoTIFF de máscara, export GeoJSON e preservação de CRS/EPSG. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Segmentation`
- **Bounded Contexts envolvidos:** `Segmentation`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0801;GEO-0802;GEO-0803;GEO-0804;GEO-0805

| Partição | Issues |
|---|---:|
| Segmentation | 5 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/segmentation`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

SAM 3, SAMGeo, PyTorch, CUDA, Rasterio, GeoPandas/Shapely, FastAPI workers.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Segmentação, modelos foundation, georreferenciamento de máscaras, UX de revisão.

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

## Sprint 2.3 — SAM 3 e SAMGeo para seleção inteligente

*Feito:* Não feito  

*Issues relacionadas:* GEO-0801, GEO-0802, GEO-0803, GEO-0804, GEO-0805  

*Persona:* Analista GIS / usuário que precisa selecionar feições rapidamente  

*História de usuário:* Como usuário, quero selecionar objetos por clique, caixa, texto ou exemplo para reduzir trabalho manual de máscara.  

*Contexto:* A seleção inteligente é diferencial do SaaS, mas deve preservar alinhamento geoespacial e revisão humana.  

*Caso de uso:* Usuário escreve “edificações” ou clica em uma estrutura; sistema propõe máscaras candidatas e permite revisar/aceitar.  

*Tarefa:* Implementar SegmentationService, SAM 3 por ponto/box/texto/exemplar e ponte SAMGeo para máscara georreferenciada/export vetorial.  


*Issues detalhadas:*


- **GEO-0801 — SegmentationService:** interface única, recebe patch, retorna máscaras e não depende da UI.

- **GEO-0802 — SAM 3 por ponto/box:** ponto positivo, negativo, box, máscaras candidatas e seleção pelo usuário.

- **GEO-0803 — SAM 3 por texto/conceito:** prompt textual, instâncias, filtros por confiança/área e seleção múltipla.

- **GEO-0804 — SAM 3 por exemplar:** crop exemplar, busca similar, retorno de máscaras e revisão.

- **GEO-0805 — SAMGeo:** máscara pixel→geo, export GeoTIFF de máscara, export GeoJSON e preservação de CRS/EPSG.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Seleção inteligente integrada ao fluxo de edição e vetorização.  

*Skills:* Segmentação, modelos foundation, georreferenciamento de máscaras, UX de revisão.  

*Tecnologias:* SAM 3, SAMGeo, PyTorch, CUDA, Rasterio, GeoPandas/Shapely, FastAPI workers.  

*Arquivos/destinos:* `/services/segmentation-service`, `/packages/ai-backends/sam`, `/packages/geo-core/masks`, `/apps/web/src/features/segmentation`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md`](../../10-audit/phase-f-reviews/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
