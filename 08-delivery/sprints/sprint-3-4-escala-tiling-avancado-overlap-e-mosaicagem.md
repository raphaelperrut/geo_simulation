# Sprint 3.4 — Escala, tiling avançado, overlap e mosaicagem

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 3
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2901, GEO-2902, GEO-2903, GEO-2904, GEO-2905, GEO-2906, GEO-2907
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Processamento robusto em escala com custo e memória controlados.

## Contexto de produto

### Persona

Engenheiro de plataforma / operador de processamento em escala

### História de usuário

Como operador, quero processar áreas maiores por tiles com overlap, retry e mosaicagem sem perder alinhamento geoespacial.

### Contexto

Áreas grandes não devem ser editadas de uma vez. Escala exige processamento por tile, controle de memória e validação de deslocamento.

### Caso de uso

Usuário solicita workflow em área grande; sistema divide em tiles com overlap, processa, permite retry por tile e monta mosaico final.

## Escopo de execução

Expandir extração de patches, overlay tiling, fila GPU, limites de ROI, registro local, registro WMS/XYZ e mosaicagem com overlap.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2901](../issues/GEO-2901.md) | INTEGRAL | Otimizar extração de patches | leitura por janela, cache controlado, menos I/O e benchmark. |
| [GEO-2902](../issues/GEO-2902.md) | INTEGRAL | Otimizar overlay tiling | evita tiles vazios, compressão e invalidação eficiente. |
| [GEO-2903](../issues/GEO-2903.md) | INTEGRAL | Otimizar fila GPU | prioridade, timeout por engine, cancelamento e retry inteligente. |
| [GEO-2904](../issues/GEO-2904.md) | INTEGRAL | Limitar ROI grande | UI alerta, backend bloqueia e sugere dividir edição. |
| [GEO-2905](../issues/GEO-2905.md) | INTEGRAL | Registro local de arquivo grande | `POST /assets/register-local`, allowlist, leitura por janela, COG e proteção contra path traversal. |
| [GEO-2906](../issues/GEO-2906.md) | INTEGRAL | Registro operacional WMS/XYZ | `POST /assets/register-wms`, `POST /assets/register-xyz`, preview, política de cache/edição e auditoria. |
| [GEO-2907](../issues/GEO-2907.md) | INTEGRAL | Tiling com overlap e mosaicagem | processamento por tile, overlap configurável, retry por tile, cancelamento, logs e validação de alinhamento. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Raster`
- **Bounded Contexts envolvidos:** `Raster`, `Catalog`, `Editing`, `Processing`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-2901;GEO-2902;GEO-2903;GEO-2904;GEO-2905;GEO-2906;GEO-2907

| Partição | Issues |
|---|---:|
| Catalog | 2 |
| Editing | 1 |
| Processing | 1 |
| Raster | 3 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/raster`, `/contexts/catalog`, `/contexts/editing`, `/contexts/processing`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Celery/RQ/Arq, Redis, Rasterio/GDAL, NumPy, MinIO/S3, Kubernetes opcional.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Processamento distribuído, tiling raster, filas GPU, performance, GIS em escala.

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

- Não reimplementar GEO-2902/2903/2905/2906/2907; executar extensão de escala, benchmark e hardening sobre baseline de 2.11.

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

## Sprint 3.4 — Escala, tiling avançado, overlap e mosaicagem

*Feito:* Não feito  

*Issues relacionadas:* GEO-2901, GEO-2902, GEO-2903, GEO-2904, GEO-2905, GEO-2906, GEO-2907  

*Persona:* Engenheiro de plataforma / operador de processamento em escala  

*História de usuário:* Como operador, quero processar áreas maiores por tiles com overlap, retry e mosaicagem sem perder alinhamento geoespacial.  

*Contexto:* Áreas grandes não devem ser editadas de uma vez. Escala exige processamento por tile, controle de memória e validação de deslocamento.  

*Caso de uso:* Usuário solicita workflow em área grande; sistema divide em tiles com overlap, processa, permite retry por tile e monta mosaico final.  

*Tarefa:* Expandir extração de patches, overlay tiling, fila GPU, limites de ROI, registro local, registro WMS/XYZ e mosaicagem com overlap.  


*Issues detalhadas:*


- **GEO-2901 — Otimizar extração de patches:** leitura por janela, cache controlado, menos I/O e benchmark.

- **GEO-2902 — Otimizar overlay tiling:** evita tiles vazios, compressão e invalidação eficiente.

- **GEO-2903 — Otimizar fila GPU:** prioridade, timeout por engine, cancelamento e retry inteligente.

- **GEO-2904 — Limitar ROI grande:** UI alerta, backend bloqueia e sugere dividir edição.

- **GEO-2905 — Registro local de arquivo grande:** `POST /assets/register-local`, allowlist, leitura por janela, COG e proteção contra path traversal.

- **GEO-2906 — Registro operacional WMS/XYZ:** `POST /assets/register-wms`, `POST /assets/register-xyz`, preview, política de cache/edição e auditoria.

- **GEO-2907 — Tiling com overlap e mosaicagem:** processamento por tile, overlap configurável, retry por tile, cancelamento, logs e validação de alinhamento.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Processamento robusto em escala com custo e memória controlados.  

*Skills:* Processamento distribuído, tiling raster, filas GPU, performance, GIS em escala.  

*Tecnologias:* Celery/RQ/Arq, Redis, Rasterio/GDAL, NumPy, MinIO/S3, Kubernetes opcional.  

*Arquivos/destinos:* `/services/worker-gpu/tiling`, `/services/tile-service`, `/packages/raster-core/mosaic`, `/docs/performance`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md`](../../10-audit/phase-f-reviews/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md)
- **Ocorrências revisadas:** `7`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
