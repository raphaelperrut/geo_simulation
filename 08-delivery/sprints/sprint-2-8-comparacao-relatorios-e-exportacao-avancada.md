# Sprint 2.8 — Comparação, relatórios e exportação avançada

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-2202, GEO-2203, GEO-2303, GEO-2304, GEO-2305, GEO-1606
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Resultado do sprint

Entregáveis geoespaciais auditáveis para uso técnico/gerencial, com provenance
sintética interoperável, recuperação e verificação endurecidas.

## Contexto de produto

### Persona

Gestor técnico / analista responsável por entrega

### História de usuário

Como analista, quero comparar real versus simulado e exportar produtos com proveniência completa para documentação e decisão.

### Contexto

SaaS operacional precisa gerar produto final auditável, não apenas preview visual.

### Caso de uso

Usuário aceita uma simulação, gera relatório de cenário, exporta COG/GeoTIFF e
pacote de auditoria com DeliveryManifest completo, valida C2PA e recupera
provenance por soft binding após transformações suportadas.

## Escopo de execução

Implementar diferença visual/por classe, relatório de cenário, export COG,
pacote de auditoria completo, C2PA interoperability/recovery, robustness e
profiles por formato, verificação de assets re-encoded, negative/tamper cases,
metadados de proveniência e GeoTIFF writer resiliente.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2202](../issues/GEO-2202.md) | INTEGRAL | Diferença visual e por classe | diferença de pixels, diferença de segmentação e métricas por classe. |
| [GEO-2203](../issues/GEO-2203.md) | INTEGRAL | Relatório de cenário | discrimina claramente real e simulado, lista prompts/modelos e métricas. |
| [GEO-2303](../issues/GEO-2303.md) | INTEGRAL | Export COG | COG válido, overviews, compressão e leitura por janela. |
| [GEO-2304](../issues/GEO-2304.md) | INTEGRAL | Pacote de auditoria | prompts, máscaras, engines, parâmetros, bbox, fonte, disclaimers, outputs e hashes. |
| [GEO-2305](../issues/GEO-2305.md) | INTEGRAL | Metadados de proveniência em GeoTIFF/COG | arquivos exportados incluem tags de IA, prompt/template, request_id, bbox, CRS, resolução, hash e indicador de cenário sintético quando apl… |
| [GEO-1606](../issues/GEO-1606.md) | INTEGRAL | GeoTIFF writer resiliente | escreve GeoTIFF tiled/comprimido com overviews e metadados; se falhar, gera fallback diagnosticável sem perder o output bruto. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Storage`
- **Bounded Contexts envolvidos:** `Analysis`, `Storage`, `Processing`, `Raster`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-2202;GEO-2203;GEO-2303;GEO-2304;GEO-2305;GEO-1606

| Partição | Issues |
|---|---:|
| Analysis | 2 |
| Processing | 1 |
| Raster | 1 |
| Storage | 2 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/analysis`, `/contexts/storage`, `/contexts/processing`, `/contexts/raster`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Rasterio/GDAL, rio-cogeo opcional, Jinja2/HTML/PDF, PostgreSQL, MinIO/S3.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Relatórios GIS, export COG, metadados, auditoria, qualidade de entrega.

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

- GEO-2304 é extensão compatível do pacote mínimo já entregue em 1.11.

### Emenda ADR-082 — demo de fechamento

O fechamento demonstra DeliveryManifest completo, interoperabilidade C2PA,
robustez/recovery, verificação após recompressão/re-encoding, resize e crop
dentro dos profiles suportados e evidência negativa/tamper. Signing/key
hardening aplicável usa secret manager/KMS; não duplica o MVP de 1.11.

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

## Sprint 2.8 — Comparação, relatórios e exportação avançada

*Feito:* Não feito  

*Issues relacionadas:* GEO-2202, GEO-2203, GEO-2303, GEO-2304, GEO-2305, GEO-1606  

*Persona:* Gestor técnico / analista responsável por entrega  

*História de usuário:* Como analista, quero comparar real versus simulado e exportar produtos com proveniência completa para documentação e decisão.  

*Contexto:* SaaS operacional precisa gerar produto final auditável, não apenas preview visual.  

*Caso de uso:* Usuário aceita uma simulação, gera relatório de cenário, exporta COG/GeoTIFF e pacote de auditoria com metadados de IA.  

*Tarefa:* Implementar diferença visual/por classe, relatório de cenário, export COG, pacote de auditoria completo, metadados de proveniência e GeoTIFF writer resiliente.  


*Issues detalhadas:*


- **GEO-2202 — Diferença visual e por classe:** diferença de pixels, diferença de segmentação e métricas por classe.

- **GEO-2203 — Relatório de cenário:** discrimina claramente real e simulado, lista prompts/modelos e métricas.

- **GEO-2303 — Export COG:** COG válido, overviews, compressão e leitura por janela.

- **GEO-2304 — Pacote de auditoria:** prompts, máscaras, engines, parâmetros, bbox, fonte, disclaimers, outputs e hashes.

- **GEO-2305 — Metadados de proveniência em GeoTIFF/COG:** arquivos exportados incluem tags de IA, prompt/template, request_id, bbox, CRS, resolução, hash e indicador de cenário sintético quando apl…

- **GEO-1606 — GeoTIFF writer resiliente:** escreve GeoTIFF tiled/comprimido com overviews e metadados; se falhar, gera fallback diagnosticável sem perder o output bruto.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Entregáveis geoespaciais auditáveis para uso técnico/gerencial.  

*Skills:* Relatórios GIS, export COG, metadados, auditoria, qualidade de entrega.  

*Tecnologias:* Rasterio/GDAL, rio-cogeo opcional, Jinja2/HTML/PDF, PostgreSQL, MinIO/S3.  

*Arquivos/destinos:* `/services/export-service`, `/packages/raster-core/geotiff_writer`, `/apps/api/routes/reports.py`, `/docs/reports/templates`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md`](../../10-audit/phase-f-reviews/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md)
- **Ocorrências revisadas:** `6`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
