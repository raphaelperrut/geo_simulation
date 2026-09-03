# Sprint 1.11 — Exportação básica, observabilidade e harness mínimo

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2301, GEO-2302, GEO-2304, GEO-2601, GEO-2606, GEO-2701, GEO-2702, GEO-2703, GEO-2705
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

MVP exportável, observável e minimamente validado, com provenance detectável e
fail-closed para imagem visual modificada por IA.

## Contexto de produto

### Persona

Analista GIS / responsável técnico por validação

### História de usuário

Como analista, quero exportar resultados permitidos e ter logs/testes mínimos para confiar que o sistema não perdeu georreferenciamento.

### Contexto

O MVP precisa demonstrar uso prático: exportar e provar rastreabilidade/qualidade mínima.

### Caso de uso

Usuário exporta PNG e GeoTIFF permitido; uma imagem visual AI-modified recebe
provenance C2PA-compatible e watermark invisível, pode ser verificada sem perder
validade geoespacial e oferece tutorial de interpretação.

## Escopo de execução

Implementar export PNG/GeoTIFF, pacote de auditoria mínimo, marking/provenance
fail-closed para visual AI-modified, verificador/tutorial mínimos, logs
estruturados, taxonomia de erros e harness com poucos cenários.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2301](../issues/GEO-2301.md) | INTEGRAL | Export PNG composto | base + overlays ativos e aviso de fonte quando necessário. |
| [GEO-2302](../issues/GEO-2302.md) | INTEGRAL | Export GeoTIFF composto | somente fontes permitidas, CRS/transform preservados e testes com EPSG real. |
| [GEO-2304](../issues/GEO-2304.md) | INTEGRAL | Pacote de auditoria | prompts, máscaras, engines, parâmetros, bbox, fonte, disclaimers, outputs e hashes. |
| [GEO-2601](../issues/GEO-2601.md) | INTEGRAL | Logs estruturados | request_id, job_id, user_id, project_id, engine, duração e erro. |
| [GEO-2606](../issues/GEO-2606.md) | INTEGRAL | Taxonomia de erros | códigos estáveis, mensagens amigáveis, causa técnica e ação de recuperação para todos os erros críticos. |
| [GEO-2701](../issues/GEO-2701.md) | INTEGRAL | Dataset de regressão | pelo menos 14 cenários reais/licenciados, prompts, máscaras e baselines. |
| [GEO-2702](../issues/GEO-2702.md) | INTEGRAL | Runner de benchmark | executa backends, salva outputs e registra métricas. |
| [GEO-2703](../issues/GEO-2703.md) | INTEGRAL | Scorecard | outside-mask, leakage, edge quality, prompt adherence, runtime, VRAM e avaliação humana. |
| [GEO-2705](../issues/GEO-2705.md) | INTEGRAL | Harness de captura/exportação | testa CRS inválido, rotação, antimeridiano, polar, ROI grande, ROI pequena, GeoTIFF writer e fallback. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Processing`
- **Bounded Contexts envolvidos:** `Processing`, `Raster`, `Storage`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-2301;GEO-2302;GEO-2304;GEO-2601;GEO-2606;GEO-2701;GEO-2702;GEO-2703;GEO-2705

| Partição | Issues |
|---|---:|
| PLATFORM | 3 |
| Processing | 4 |
| Raster | 1 |
| Storage | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/processing`, `/contexts/raster`, `/contexts/storage`, `/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Rasterio/GDAL, FastAPI, structlog/logging, pytest, MinIO/S3, PostgreSQL.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Export GIS, logs estruturados, qualidade, testes de regressão, auditoria técnica.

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

- GEO-2304 entrega baseline do pacote de auditoria; 2.8 somente estende.
- GEO-2705 completa o harness iniciado parcialmente em 0.2.

### Emenda ADR-082 — demo de fechamento

O fechamento demonstra que `AI_MODIFIED_VISUAL_IMAGE` não é exportada sem
marcação, recebe provenance detectável, pode ser verificada, preserva CRS,
transform, dimensions, bands, nodata, alpha e footprint e apresenta o tutorial
**Como verificar se uma imagem contém modificações sintéticas**. Interoperability,
recovery e robustness avançados permanecem em 2.8.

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

## Sprint 1.11 — Exportação básica, observabilidade e harness mínimo

*Feito:* Não feito  

*Issues relacionadas:* GEO-2301, GEO-2302, GEO-2304, GEO-2601, GEO-2606, GEO-2701, GEO-2702, GEO-2703, GEO-2705  

*Persona:* Analista GIS / responsável técnico por validação  

*História de usuário:* Como analista, quero exportar resultados permitidos e ter logs/testes mínimos para confiar que o sistema não perdeu georreferenciamento.  

*Contexto:* O MVP precisa demonstrar uso prático: exportar e provar rastreabilidade/qualidade mínima.  

*Caso de uso:* Usuário exporta PNG e GeoTIFF permitido; suporte técnico consulta logs e qualidade do run.  

*Tarefa:* Implementar export PNG/GeoTIFF, pacote de auditoria mínimo, logs estruturados, taxonomia de erros e harness com poucos cenários.  


*Issues detalhadas:*


- **GEO-2301 — Export PNG composto:** base + overlays ativos e aviso de fonte quando necessário.

- **GEO-2302 — Export GeoTIFF composto:** somente fontes permitidas, CRS/transform preservados e testes com EPSG real.

- **GEO-2304 — Pacote de auditoria:** prompts, máscaras, engines, parâmetros, bbox, fonte, disclaimers, outputs e hashes.

- **GEO-2601 — Logs estruturados:** request_id, job_id, user_id, project_id, engine, duração e erro.

- **GEO-2606 — Taxonomia de erros:** códigos estáveis, mensagens amigáveis, causa técnica e ação de recuperação para todos os erros críticos.

- **GEO-2701 — Dataset de regressão:** pelo menos 14 cenários reais/licenciados, prompts, máscaras e baselines.

- **GEO-2702 — Runner de benchmark:** executa backends, salva outputs e registra métricas.

- **GEO-2703 — Scorecard:** outside-mask, leakage, edge quality, prompt adherence, runtime, VRAM e avaliação humana.

- **GEO-2705 — Harness de captura/exportação:** testa CRS inválido, rotação, antimeridiano, polar, ROI grande, ROI pequena, GeoTIFF writer e fallback.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* MVP exportável, observável e minimamente validado.  

*Skills:* Export GIS, logs estruturados, qualidade, testes de regressão, auditoria técnica.  

*Tecnologias:* Rasterio/GDAL, FastAPI, structlog/logging, pytest, MinIO/S3, PostgreSQL.  

*Arquivos/destinos:* `/services/export-service`, `/packages/test-harness`, `/apps/api/routes/export.py`, `/docs/quality/harness.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md`](../../10-audit/phase-f-reviews/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md)
- **Ocorrências revisadas:** `9`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
