# Linguagem ubíqua

| Termo | Contexto owner | Definição normativa | Não confundir com |
|---|---|---|---|
| Organization | Identity | unidade tenant-scoped que reúne membros e autorizações | Project |
| Project | Projects | contêiner de trabalho do usuário | diretório físico ou bucket |
| Scene | Projects | composição lógica de camadas e referências em um projeto | raster file |
| Data Source | Catalog | descrição de origem local/remota e suas políticas | Raster Dataset |
| Provider Policy | Catalog | decisão versionada sobre visualizar, capturar, processar, reter e exportar | role de usuário |
| Raster Dataset | Raster | representação lógica com grid e versões raster | Artifact |
| Grid Spec | Raster | CRS, transform, shape, bounds, resolução, nodata e pixel semantics | metadata genérico |
| Edit Session | Editing | ciclo de intenção, operações e revisões sobre uma scene | Workflow Run |
| Edit Operation | Editing | intenção de mudança geoespacial | Job |
| Edit Revision | Editing | estado lógico reversível e aceitável da edição | arquivo de saída |
| Segmentation Run | Segmentation | execução semântica que produz seleção/máscara | AI invocation |
| Classification Run | Segmentation | atribuição de classes a raster/feições | Analysis Run |
| Model Registration | AI | registro imutável de versão, hash, licença e limites de modelo | backend process |
| Capability | AI | capacidade estável independente do nome do modelo | template |
| Route Decision | AI | seleção auditável de backend/modelo elegível | scheduling de job |
| Prompt Bundle | AI | entrada textual e referências reproduzíveis | texto digitado isolado |
| Artifact | Storage | registro imutável de um objeto, hash, media type e lineage | Raster Dataset ou Edit Revision |
| Workflow Run | Processing | instância de coordenação de uma intenção | Edit Session |
| Operation | Processing | etapa lógica do plano de execução | Edit Operation |
| Job | Processing | unidade assíncrona roteável | domínio da edição |
| Task Attempt | Processing | tentativa física de um job | retry como novo job |
| Analysis Run | Analysis | execução de regra analítica com inputs e parâmetros | segmentation/classification |
| Scenario Report | Analysis | interpretação/relatório derivado de comparações | audit package |

## Termos banidos sem qualificador

`asset`, `layer`, `run`, `operation`, `result`, `model`, `source` e `job data` devem ser qualificados pelo contexto ou pelo tipo canônico. Exemplo: `Storage Artifact`, `Projects LayerReference`, `Processing Operation`, `Editing EditOperation`.
