# Sprint 2.11 — Performance operacional, registros avançados e Release Candidate

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2902, GEO-2903, GEO-2905, GEO-2906, GEO-2907, GEO-3201, GEO-3202, GEO-3203, GEO-3204, GEO-3206
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Release Candidate dos fluxos disponíveis até 2.11, sem o E2E de índice espectral posterior.

## Contexto de produto

### Persona

Tech lead / gestor de release

### História de usuário

Como gestor de release, quero validar fluxos E2E com fontes reais/licenciadas, múltiplos backends e performance aceitável antes de declarar RC.

### Contexto

O RC deve provar que o produto funciona ponta a ponta em mosaico local, WMS/XYZ, Google Satellite como referência, múltiplos backends e exportação, sem cálculo de índices ainda não entregue.

### Caso de uso

Equipe executa suíte E2E completa em staging, corrige regressões e congela RC funcional.

## Escopo de execução

Otimizar overlay tiling/fila GPU, registro local de arquivo grande, registro operacional WMS/XYZ, tiling com overlap/mosaicagem e E2E dos fluxos disponíveis do RC, excluído GEO-3205 até 3.2.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2902](../issues/GEO-2902.md) | INTEGRAL | Otimizar overlay tiling | evita tiles vazios, compressão e invalidação eficiente. |
| [GEO-2903](../issues/GEO-2903.md) | INTEGRAL | Otimizar fila GPU | prioridade, timeout por engine, cancelamento e retry inteligente. |
| [GEO-2905](../issues/GEO-2905.md) | INTEGRAL | Registro local de arquivo grande | `POST /assets/register-local`, allowlist, leitura por janela, COG e proteção contra path traversal. |
| [GEO-2906](../issues/GEO-2906.md) | INTEGRAL | Registro operacional WMS/XYZ | `POST /assets/register-wms`, `POST /assets/register-xyz`, preview, política de cache/edição e auditoria. |
| [GEO-2907](../issues/GEO-2907.md) | INTEGRAL | Tiling com overlap e mosaicagem | processamento por tile, overlap configurável, retry por tile, cancelamento, logs e validação de alinhamento. |
| [GEO-3201](../issues/GEO-3201.md) | INTEGRAL | E2E sobre mosaico local | abrir GeoTIFF, selecionar, editar, overlay, undo e export GeoTIFF. |
| [GEO-3202](../issues/GEO-3202.md) | INTEGRAL | E2E sobre WMS/WMTS/XYZ custom | cadastrar fonte, visualizar, aceitar responsabilidade, editar ROI, overlay e audit log. |
| [GEO-3203](../issues/GEO-3203.md) | INTEGRAL | E2E sobre Google Satellite | camada abre, tentativa de edição exige aceite, backend bloqueia sem aceite, audit log registra e overlay aparece por cima. |
| [GEO-3204](../issues/GEO-3204.md) | INTEGRAL | E2E múltiplos backends | LaMa remove, Qwen edita por instrução, SDXL+ControlNet edita por path, PowerPaint substitui e outputs viram overlays. |
| [GEO-3206](../issues/GEO-3206.md) | INTEGRAL | E2E exportação e auditoria | exporta artefatos permitidos, bloqueia artefatos não permitidos e gera pacote completo. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Catalog`
- **Bounded Contexts envolvidos:** `Catalog`, `Raster`, `Processing`, `AI`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-2902;GEO-2903;GEO-2905;GEO-2906;GEO-2907;GEO-3201;GEO-3202;GEO-3203;GEO-3204;GEO-3206

| Partição | Issues |
|---|---:|
| AI | 1 |
| Catalog | 4 |
| Processing | 2 |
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

`/contexts/catalog`, `/contexts/raster`, `/contexts/processing`, `/contexts/ai`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

FastAPI, Rasterio/GDAL, Redis/Celery, MinIO/S3, Playwright/Cypress, pytest.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Performance, E2E testing, hardening, release management, GIS em escala.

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

- GEO-2902/2903/2905/2906/2907 entregam baseline de RC; 3.4 apenas amplia e benchmarka escala.
- GEO-3203 comprova Google `VIEW_ONLY`; GEO-3204 só exige backends aprovados, não experimentais.

## Checklist de encerramento

- [ ] todas as issues do sprint possuem evidência verificável;
- [ ] critérios de aceite atendidos;
- [ ] lint, typecheck, testes e `doctor` aprovados;
- [ ] documentação e contratos afetados atualizados;
- [ ] artefatos, logs e metadados rastreáveis;
- [ ] revisão independente concluída;
- [ ] rollback demonstrado ou documentado;
- [ ] status do sprint atualizado somente após integração.

## Emenda corrente de alocação

GEO-3205 foi movida para 3.2: o RC não exige nem declara concluído seu E2E com índice real. O trecho-fonte abaixo é histórico e não restabelece essa alocação ou gate. Demais critérios e predecessores permanecem.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 2.11 — Performance operacional, registros avançados e Release Candidate

*Feito:* Não feito  

*Issues relacionadas:* GEO-2902, GEO-2903, GEO-2905, GEO-2906, GEO-2907, GEO-3201, GEO-3202, GEO-3203, GEO-3204, GEO-3205, GEO-3206  

*Persona:* Tech lead / gestor de release  

*História de usuário:* Como gestor de release, quero validar fluxos E2E com fontes reais/licenciadas, múltiplos backends e performance aceitável antes de declarar RC.  

*Contexto:* O RC deve provar que o produto funciona ponta a ponta em mosaico local, WMS/XYZ, Google Satellite como referência, múltiplos backends, análise e exportação.  

*Caso de uso:* Equipe executa suíte E2E completa em staging, corrige regressões e congela RC funcional.  

*Tarefa:* Otimizar overlay tiling/fila GPU, registro local de arquivo grande, registro operacional WMS/XYZ, tiling com overlap/mosaicagem e E2E completo do RC.  


*Issues detalhadas:*


- **GEO-2902 — Otimizar overlay tiling:** evita tiles vazios, compressão e invalidação eficiente.

- **GEO-2903 — Otimizar fila GPU:** prioridade, timeout por engine, cancelamento e retry inteligente.

- **GEO-2905 — Registro local de arquivo grande:** `POST /assets/register-local`, allowlist, leitura por janela, COG e proteção contra path traversal.

- **GEO-2906 — Registro operacional WMS/XYZ:** `POST /assets/register-wms`, `POST /assets/register-xyz`, preview, política de cache/edição e auditoria.

- **GEO-2907 — Tiling com overlap e mosaicagem:** processamento por tile, overlap configurável, retry por tile, cancelamento, logs e validação de alinhamento.

- **GEO-3201 — E2E sobre mosaico local:** abrir GeoTIFF, selecionar, editar, overlay, undo e export GeoTIFF.

- **GEO-3202 — E2E sobre WMS/WMTS/XYZ custom:** cadastrar fonte, visualizar, aceitar responsabilidade, editar ROI, overlay e audit log.

- **GEO-3203 — E2E sobre Google Satellite:** camada abre, tentativa de edição exige aceite, backend bloqueia sem aceite, audit log registra e overlay aparece por cima.

- **GEO-3204 — E2E múltiplos backends:** LaMa remove, Qwen edita por instrução, SDXL+ControlNet edita por path, PowerPaint substitui e outputs viram overlays.

- **GEO-3205 — E2E análise:** segmenta, vetoriza, calcula índice quando bandas existem e gera relatório.

- **GEO-3206 — E2E exportação e auditoria:** exporta artefatos permitidos, bloqueia artefatos não permitidos e gera pacote completo.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Release Candidate funcional e validado em cenários reais.  

*Skills:* Performance, E2E testing, hardening, release management, GIS em escala.  

*Tecnologias:* FastAPI, Rasterio/GDAL, Redis/Celery, MinIO/S3, Playwright/Cypress, pytest.  

*Arquivos/destinos:* `/apps/api/routes/assets.py`, `/services/tile-service`, `/tests/e2e`, `/docs/release/rc_checklist.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


# Fase 3 — Plataforma avançada

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md`](../../10-audit/phase-f-reviews/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md)
- **Ocorrências revisadas:** `10`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
