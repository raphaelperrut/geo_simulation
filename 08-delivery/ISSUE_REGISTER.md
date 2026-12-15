# Registro de issues

## Mapeamento DDD — Fase C

As 230 issues possuem enquadramento DDD na matriz `../10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`. Issues de domínio têm um Bounded Context primário; issues transversais usam `delivery_scope=PLATFORM` e não recebem owner de domínio. O enquadramento, os destinos e os slices também estão materializados em cada arquivo.

- Total geral: **230**
- Issues fundacionais da etapa A0: **56** (`FOUND-0001`–`FOUND-0056`)
- Issues GEO da fonte histórica roadmap v1.7: **173**
- Issues GEO canônicas atuais: **174** (`GEO-*`), incluindo `GEO-1003` do rebaseline atual
- Fase B aprovada; implementação de produto permanece bloqueada até Gate A0 PASS.
- **Visão por contexto:** [`contexts/`](contexts/).
- Issues da reestruturação de 14/12/2026: **18** (`#480`–`#497`, sem código `GEO-*`/`FOUND-*`; ver seção "Issues de reestruturação").

| Issue | Título canônico | Sprints | Truncamento associado | Arquivo |
|---|---|---|---|---|
| FOUND-0001 | Materializar o layout normativo do monorepo | A0.1 | Não | [issues/FOUND-0001.md](issues/FOUND-0001.md) |
| FOUND-0002 | Configurar regras automáticas de dependência | A0.1 | Não | [issues/FOUND-0002.md](issues/FOUND-0002.md) |
| FOUND-0003 | Materializar bounded contexts e owners | A0.1 | Não | [issues/FOUND-0003.md](issues/FOUND-0003.md) |
| FOUND-0004 | Definir convenções de módulos e limite de tamanho | A0.1 | Não | [issues/FOUND-0004.md](issues/FOUND-0004.md) |
| FOUND-0005 | Gerar skeleton de domain e application | A0.1 | Não | [issues/FOUND-0005.md](issues/FOUND-0005.md) |
| FOUND-0006 | Centralizar contratos compartilhados | A0.1 | Não | [issues/FOUND-0006.md](issues/FOUND-0006.md) |
| FOUND-0007 | Definir ownership de migrations | A0.1 | Não | [issues/FOUND-0007.md](issues/FOUND-0007.md) |
| FOUND-0008 | Configurar lint, typecheck e formatting unificados | A0.1 | Não | [issues/FOUND-0008.md](issues/FOUND-0008.md) |
| FOUND-0009 | Configurar testes por camada e package | A0.1 | Não | [issues/FOUND-0009.md](issues/FOUND-0009.md) |
| FOUND-0010 | Criar harness mínimo de arquitetura | A0.1 | Não | [issues/FOUND-0010.md](issues/FOUND-0010.md) |
| FOUND-0011 | Definir política de branches, worktrees e ownership | A0.1 | Não | [issues/FOUND-0011.md](issues/FOUND-0011.md) |
| FOUND-0012 | Criar templates de handoff e rollback fundacional | A0.1 | Não | [issues/FOUND-0012.md](issues/FOUND-0012.md) |
| FOUND-0013 | Atualizar AGENTS e context packs para A0 | A0.1 | Não | [issues/FOUND-0013.md](issues/FOUND-0013.md) |
| FOUND-0014 | Executar review independente da fundação modular | A0.1 | Não | [issues/FOUND-0014.md](issues/FOUND-0014.md) |
| FOUND-0015 | Definir schema base multi-tenant | A0.2 | Não | [issues/FOUND-0015.md](issues/FOUND-0015.md) |
| FOUND-0016 | Definir autorização contextual server-side | A0.2 | Não | [issues/FOUND-0016.md](issues/FOUND-0016.md) |
| FOUND-0017 | Criar abstração de Unit of Work | A0.2 | Não | [issues/FOUND-0017.md](issues/FOUND-0017.md) |
| FOUND-0018 | Definir Transactional Outbox | A0.2 | Não | [issues/FOUND-0018.md](issues/FOUND-0018.md) |
| FOUND-0019 | Modelar WorkflowRun e Operation | A0.2 | Não | [issues/FOUND-0019.md](issues/FOUND-0019.md) |
| FOUND-0020 | Modelar Job e TaskAttempt | A0.2 | Não | [issues/FOUND-0020.md](issues/FOUND-0020.md) |
| FOUND-0021 | Definir idempotência e fingerprints | A0.2 | Não | [issues/FOUND-0021.md](issues/FOUND-0021.md) |
| FOUND-0022 | Definir máquina de estados e cancelamento | A0.2 | Não | [issues/FOUND-0022.md](issues/FOUND-0022.md) |
| FOUND-0023 | Modelar Artifact e lineage | A0.2 | Não | [issues/FOUND-0023.md](issues/FOUND-0023.md) |
| FOUND-0024 | Definir política de retenção e garbage collection | A0.2 | Não | [issues/FOUND-0024.md](issues/FOUND-0024.md) |
| FOUND-0025 | Definir adapter S3/MinIO e naming seguro | A0.2 | Não | [issues/FOUND-0025.md](issues/FOUND-0025.md) |
| FOUND-0026 | Definir envelope de eventos e correlação | A0.2 | Não | [issues/FOUND-0026.md](issues/FOUND-0026.md) |
| FOUND-0027 | Criar testes de contrato de persistência e outbox | A0.2 | Não | [issues/FOUND-0027.md](issues/FOUND-0027.md) |
| FOUND-0028 | Executar review independente de tenancy e execução | A0.2 | Não | [issues/FOUND-0028.md](issues/FOUND-0028.md) |
| FOUND-0029 | Materializar Geospatial Reference Contract | A0.3 | Não | [issues/FOUND-0029.md](issues/FOUND-0029.md) |
| FOUND-0030 | Definir primitives tela–mapa–raster–pixel | A0.3 | Não | [issues/FOUND-0030.md](issues/FOUND-0030.md) |
| FOUND-0031 | Definir pipeline de validação COG | A0.3 | Não | [issues/FOUND-0031.md](issues/FOUND-0031.md) |
| FOUND-0032 | Materializar Provider Policy Contract | A0.3 | Não | [issues/FOUND-0032.md](issues/FOUND-0032.md) |
| FOUND-0033 | Materializar Remote Source Gateway Contract | A0.3 | Não | [issues/FOUND-0033.md](issues/FOUND-0033.md) |
| FOUND-0034 | Materializar Prompt Bundle Contract | A0.3 | Não | [issues/FOUND-0034.md](issues/FOUND-0034.md) |
| FOUND-0035 | Materializar Edit Case Registry Contract | A0.3 | Não | [issues/FOUND-0035.md](issues/FOUND-0035.md) |
| FOUND-0036 | Materializar Template Lifecycle Contract | A0.3 | Não | [issues/FOUND-0036.md](issues/FOUND-0036.md) |
| FOUND-0037 | Materializar AI Backend Contract | A0.3 | Não | [issues/FOUND-0037.md](issues/FOUND-0037.md) |
| FOUND-0038 | Materializar Capability Registry | A0.3 | Não | [issues/FOUND-0038.md](issues/FOUND-0038.md) |
| FOUND-0039 | Materializar Routing Contract | A0.3 | Não | [issues/FOUND-0039.md](issues/FOUND-0039.md) |
| FOUND-0040 | Materializar Execution Plan Contract | A0.3 | Não | [issues/FOUND-0040.md](issues/FOUND-0040.md) |
| FOUND-0041 | Materializar Model Manifest Contract | A0.3 | Não | [issues/FOUND-0041.md](issues/FOUND-0041.md) |
| FOUND-0042 | Executar review independente dos contratos geo/IA | A0.3 | Não | [issues/FOUND-0042.md](issues/FOUND-0042.md) |
| FOUND-0043 | Materializar Quality Gate Contract | A0.4 | Não | [issues/FOUND-0043.md](issues/FOUND-0043.md) |
| FOUND-0044 | Definir taxonomia de erros | A0.4 | Não | [issues/FOUND-0044.md](issues/FOUND-0044.md) |
| FOUND-0045 | Definir pacote de diagnóstico por job | A0.4 | Não | [issues/FOUND-0045.md](issues/FOUND-0045.md) |
| FOUND-0046 | Definir convenções de logs estruturados | A0.4 | Não | [issues/FOUND-0046.md](issues/FOUND-0046.md) |
| FOUND-0047 | Definir métricas e traces ponta a ponta | A0.4 | Não | [issues/FOUND-0047.md](issues/FOUND-0047.md) |
| FOUND-0048 | Definir baseline de segurança e segredos | A0.4 | Não | [issues/FOUND-0048.md](issues/FOUND-0048.md) |
| FOUND-0049 | Definir supply-chain gates e SBOM | A0.4 | Não | [issues/FOUND-0049.md](issues/FOUND-0049.md) |
| FOUND-0050 | Definir backup, restore e consistência | A0.4 | Não | [issues/FOUND-0050.md](issues/FOUND-0050.md) |
| FOUND-0051 | Definir API-first e geração de clientes | A0.4 | Não | [issues/FOUND-0051.md](issues/FOUND-0051.md) |
| FOUND-0052 | Definir fronteira do cliente GIS opcional | A0.4 | Não | [issues/FOUND-0052.md](issues/FOUND-0052.md) |
| FOUND-0053 | Criar matriz ADR–contrato–sprint–issue | A0.4 | Não | [issues/FOUND-0053.md](issues/FOUND-0053.md) |
| FOUND-0054 | Criar doctor documental da arquitetura | A0.4 | Não | [issues/FOUND-0054.md](issues/FOUND-0054.md) |
| FOUND-0055 | Executar Architecture Conformance Review | A0.4 | Não | [issues/FOUND-0055.md](issues/FOUND-0055.md) |
| FOUND-0056 | Emitir gate A0 Ready for Implementation Planning | A0.4 | Não | [issues/FOUND-0056.md](issues/FOUND-0056.md) |
| GEO-0001 | Criar monorepo modular | 0.1 | Sim | [issues/GEO-0001.md](issues/GEO-0001.md) |
| GEO-0002 | Documentar DDD e bounded contexts | 0.3 | Não | [issues/GEO-0002.md](issues/GEO-0002.md) |
| GEO-0003 | Criar ADRs iniciais | 0.3 | Sim | [issues/GEO-0003.md](issues/GEO-0003.md) |
| GEO-0004 | Configurar CI | 0.1, 0.2 | Não | [issues/GEO-0004.md](issues/GEO-0004.md) |
| GEO-0005 | ADR API-first e clientes | 0.1, 0.3 | Sim | [issues/GEO-0005.md](issues/GEO-0005.md) |
| GEO-0101 | Modelar Project, Scene e Layer | 1.1 | Não | [issues/GEO-0101.md](issues/GEO-0101.md) |
| GEO-0102 | Modelar DataSource e ProviderPolicy | 1.1 | Não | [issues/GEO-0102.md](issues/GEO-0102.md) |
| GEO-0103 | Modelar LicenseAttestation | 1.1 | Não | [issues/GEO-0103.md](issues/GEO-0103.md) |
| GEO-0104 | Modelar EditJob e EditOperation | 1.1 | Não | [issues/GEO-0104.md](issues/GEO-0104.md) |
| GEO-0105 | Criar contratos dos backends | 1.1 | Não | [issues/GEO-0105.md](issues/GEO-0105.md) |
| GEO-0106 | Modelar EditCaseTemplate e CaseRegistry | 2.2 | Sim | [issues/GEO-0106.md](issues/GEO-0106.md) |
| GEO-0107 | Contrato PromptBundle | 2.2 | Sim | [issues/GEO-0107.md](issues/GEO-0107.md) |
| GEO-0201 | Configurar FastAPI | 0.1 parcial, 0.2, 1.2 | Não | [issues/GEO-0201.md](issues/GEO-0201.md) |
| GEO-0202 | Configurar PostgreSQL + PostGIS | 0.1 parcial, 0.2, 1.2 | Não | [issues/GEO-0202.md](issues/GEO-0202.md) |
| GEO-0203 | Implementar repositórios | 1.2 | Não | [issues/GEO-0203.md](issues/GEO-0203.md) |
| GEO-0204 | Endpoints de projeto | 1.2 | Não | [issues/GEO-0204.md](issues/GEO-0204.md) |
| GEO-0205 | Endpoints de fonte de dados | 1.2 | Não | [issues/GEO-0205.md](issues/GEO-0205.md) |
| GEO-0206 | RunRegistry e estrutura de artefatos | 1.2 | Não | [issues/GEO-0206.md](issues/GEO-0206.md) |
| GEO-0207 | Contratos HTTP mínimos | 1.2 | Não | [issues/GEO-0207.md](issues/GEO-0207.md) |
| GEO-0208 | Persistência do Edit Case Registry | 2.2 | Sim | [issues/GEO-0208.md](issues/GEO-0208.md) |
| GEO-0209 | Endpoint de compilação de template | 2.2 | Não | [issues/GEO-0209.md](issues/GEO-0209.md) |
| GEO-0301 | Criar app web | 1.3 | Não | [issues/GEO-0301.md](issues/GEO-0301.md) |
| GEO-0302 | Integrar mapa | 1.3 | Não | [issues/GEO-0302.md](issues/GEO-0302.md) |
| GEO-0303 | Adicionar Google Satellite como camada padrão | 1.3 | Não | [issues/GEO-0303.md](issues/GEO-0303.md) |
| GEO-0304 | Adicionar WMS/WMTS/XYZ customizado | 1.3 | Não | [issues/GEO-0304.md](issues/GEO-0304.md) |
| GEO-0305 | Painel de camadas | 1.3 | Não | [issues/GEO-0305.md](issues/GEO-0305.md) |
| GEO-0306 | Swipe antes/depois no mapa | 2.1 | Não | [issues/GEO-0306.md](issues/GEO-0306.md) |
| GEO-0401 | Modal de responsabilidade | 1.4 | Não | [issues/GEO-0401.md](issues/GEO-0401.md) |
| GEO-0402 | Persistir LicenseAttestation | 1.4 | Não | [issues/GEO-0402.md](issues/GEO-0402.md) |
| GEO-0403 | Bloqueio server-side | 1.4 | Não | [issues/GEO-0403.md](issues/GEO-0403.md) |
| GEO-0404 | Audit log de fonte externa | 1.4 | Não | [issues/GEO-0404.md](issues/GEO-0404.md) |
| GEO-0501 | Leitura de GeoTIFF | 1.5 | Não | [issues/GEO-0501.md](issues/GEO-0501.md) |
| GEO-0502 | Leitura de COG por janela | 1.5 | Não | [issues/GEO-0502.md](issues/GEO-0502.md) |
| GEO-0503 | Conversão pixel ↔ coordenada | 1.5 | Não | [issues/GEO-0503.md](issues/GEO-0503.md) |
| GEO-0504 | Extração de patch com contexto | 1.5 | Não | [issues/GEO-0504.md](issues/GEO-0504.md) |
| GEO-0505 | Escrita de GeoTIFF composto | 1.5 | Não | [issues/GEO-0505.md](issues/GEO-0505.md) |
| GEO-0506 | CaptureValidator geoespacial | 1.5 | Sim | [issues/GEO-0506.md](issues/GEO-0506.md) |
| GEO-0507 | Estimativa de resolução nativa | 1.5 | Não | [issues/GEO-0507.md](issues/GEO-0507.md) |
| GEO-0508 | Pixel budget e tamanho adaptativo de patch | 1.5 | Não | [issues/GEO-0508.md](issues/GEO-0508.md) |
| GEO-0601 | Criar TileAddress e TilePyramid | 1.6 | Não | [issues/GEO-0601.md](issues/GEO-0601.md) |
| GEO-0602 | Extrair patch de fontes tileadas | 1.6 | Não | [issues/GEO-0602.md](issues/GEO-0602.md) |
| GEO-0603 | Gerar overlay com alpha | 1.6 | Não | [issues/GEO-0603.md](issues/GEO-0603.md) |
| GEO-0604 | Cortar overlay em tiles XYZ | 1.6 | Não | [issues/GEO-0604.md](issues/GEO-0604.md) |
| GEO-0605 | Renderizar overlay no mapa | 1.6 | Não | [issues/GEO-0605.md](issues/GEO-0605.md) |
| GEO-0606 | Action badges contextuais | 2.1 | Não | [issues/GEO-0606.md](issues/GEO-0606.md) |
| GEO-0701 | Brush, polígono e retângulo | 1.7 | Não | [issues/GEO-0701.md](issues/GEO-0701.md) |
| GEO-0702 | Path/scribble edit | 2.1 | Não | [issues/GEO-0702.md](issues/GEO-0702.md) |
| GEO-0703 | Editor de máscara | 1.7 | Não | [issues/GEO-0703.md](issues/GEO-0703.md) |
| GEO-0704 | Export temporário de máscara/scribble | 1.7 | Não | [issues/GEO-0704.md](issues/GEO-0704.md) |
| GEO-0705 | Ferramentas de markup assistido | 2.1 | Não | [issues/GEO-0705.md](issues/GEO-0705.md) |
| GEO-0706 | Separação clean base/guidance | 2.1 | Não | [issues/GEO-0706.md](issues/GEO-0706.md) |
| GEO-0707 | Reference assets na UI | 2.1 | Não | [issues/GEO-0707.md](issues/GEO-0707.md) |
| GEO-0708 | Rasterização segura de marcações | 2.1 | Não | [issues/GEO-0708.md](issues/GEO-0708.md) |
| GEO-0801 | SegmentationService | 2.3 | Não | [issues/GEO-0801.md](issues/GEO-0801.md) |
| GEO-0802 | SAM 3 por ponto/box | 2.3 | Não | [issues/GEO-0802.md](issues/GEO-0802.md) |
| GEO-0803 | SAM 3 por texto/conceito | 2.3 | Não | [issues/GEO-0803.md](issues/GEO-0803.md) |
| GEO-0804 | SAM 3 por exemplar | 2.3 | Não | [issues/GEO-0804.md](issues/GEO-0804.md) |
| GEO-0805 | SAMGeo | 2.3 | Não | [issues/GEO-0805.md](issues/GEO-0805.md) |
| GEO-0901 | Configurar Redis + worker | 1.8 | Não | [issues/GEO-0901.md](issues/GEO-0901.md) |
| GEO-0902 | Lifecycle de EditJob | 1.8 | Não | [issues/GEO-0902.md](issues/GEO-0902.md) |
| GEO-0903 | Persistir artefatos de job | 1.8 | Não | [issues/GEO-0903.md](issues/GEO-0903.md) |
| GEO-0904 | Progresso em tempo real | 1.8 | Não | [issues/GEO-0904.md](issues/GEO-0904.md) |
| GEO-1001 | Implementar EditRouter | 1.9 | Não | [issues/GEO-1001.md](issues/GEO-1001.md) |
| GEO-1002 | Matriz operação × backend | 1.9 | Não | [issues/GEO-1002.md](issues/GEO-1002.md) |
| GEO-1003 | Integrar AI Planner Kimi K3 ao fluxo de edição antes do Qwen Image Edit | 1.9 | Não | [issues/GEO-1003.md](issues/GEO-1003.md) |
| GEO-1004 | Router audit | 1.9 | Não | [issues/GEO-1004.md](issues/GEO-1004.md) |
| GEO-1005 | Roteamento com hints de template | 2.2 | Não | [issues/GEO-1005.md](issues/GEO-1005.md) |
| GEO-1006 | Roteamento dirigido por template | 2.2 | Sim | [issues/GEO-1006.md](issues/GEO-1006.md) |
| GEO-1007 | Model Manager | 0.2 parcial | Não | [issues/GEO-1007.md](issues/GEO-1007.md) |
| GEO-1101 | Adapter LaMa | 2.4 | Não | [issues/GEO-1101.md](issues/GEO-1101.md) |
| GEO-1102 | Remove Feature | 2.4 | Não | [issues/GEO-1102.md](issues/GEO-1102.md) |
| GEO-1103 | Cleanup/Refine | 2.4 | Não | [issues/GEO-1103.md](issues/GEO-1103.md) |
| GEO-1201 | Selecionar versão e licença | 1.9 | Não | [issues/GEO-1201.md](issues/GEO-1201.md) |
| GEO-1202 | Adapter QwenImageEditBackend | 1.9 | Não | [issues/GEO-1202.md](issues/GEO-1202.md) |
| GEO-1203 | Quick Edit | 1.9 | Não | [issues/GEO-1203.md](issues/GEO-1203.md) |
| GEO-1301 | Adapter ComfyUI/SDXL | 2.5 | Não | [issues/GEO-1301.md](issues/GEO-1301.md) |
| GEO-1302 | Path Guided Edit | 2.5 | Não | [issues/GEO-1302.md](issues/GEO-1302.md) |
| GEO-1303 | Presets técnicos | 2.5 | Não | [issues/GEO-1303.md](issues/GEO-1303.md) |
| GEO-1304 | Validação outside-mask | 2.5 | Não | [issues/GEO-1304.md](issues/GEO-1304.md) |
| GEO-1401 | Adapter PowerPaint | 2.6 | Não | [issues/GEO-1401.md](issues/GEO-1401.md) |
| GEO-1402 | Replace Feature | 2.6 | Não | [issues/GEO-1402.md](issues/GEO-1402.md) |
| GEO-1403 | Benchmark PowerPaint vs Qwen | 2.6 | Não | [issues/GEO-1403.md](issues/GEO-1403.md) |
| GEO-1501 | Execução local real | 3.1 | Não | [issues/GEO-1501.md](issues/GEO-1501.md) |
| GEO-1502 | Adapter Text2Earth | 3.1 | Não | [issues/GEO-1502.md](issues/GEO-1502.md) |
| GEO-1503 | Harness de land-use change | 3.1 | Não | [issues/GEO-1503.md](issues/GEO-1503.md) |
| GEO-1601 | MaskCompositor | 1.10 | Não | [issues/GEO-1601.md](issues/GEO-1601.md) |
| GEO-1603 | Publicar overlay tiles | 1.10 | Não | [issues/GEO-1603.md](issues/GEO-1603.md) |
| GEO-1604 | Preview antes de aceitar | 1.10 | Não | [issues/GEO-1604.md](issues/GEO-1604.md) |
| GEO-1605 | Output image validator | 1.10 | Não | [issues/GEO-1605.md](issues/GEO-1605.md) |
| GEO-1606 | GeoTIFF writer resiliente | 2.8 | Não | [issues/GEO-1606.md](issues/GEO-1606.md) |
| GEO-1607 | Quality gates por template | 2.2 | Sim | [issues/GEO-1607.md](issues/GEO-1607.md) |
| GEO-1701 | Pilha de histórico | 1.10 | Não | [issues/GEO-1701.md](issues/GEO-1701.md) |
| GEO-1702 | Undo | 1.10 | Não | [issues/GEO-1702.md](issues/GEO-1702.md) |
| GEO-1703 | Redo | 1.10 | Não | [issues/GEO-1703.md](issues/GEO-1703.md) |
| GEO-1704 | Histórico visual | 1.10 | Não | [issues/GEO-1704.md](issues/GEO-1704.md) |
| GEO-1801 | Modelo semântico inicial | 2.7 | Não | [issues/GEO-1801.md](issues/GEO-1801.md) |
| GEO-1802 | Raster classificado | 2.7 | Não | [issues/GEO-1802.md](issues/GEO-1802.md) |
| GEO-1803 | Correção manual da classificação | 2.7 | Não | [issues/GEO-1803.md](issues/GEO-1803.md) |
| GEO-1901 | Polygonize | 2.7 | Não | [issues/GEO-1901.md](issues/GEO-1901.md) |
| GEO-1902 | Skeletonize/vetorização linear | 2.7 | Não | [issues/GEO-1902.md](issues/GEO-1902.md) |
| GEO-1903 | Export vetorial | 2.7 | Não | [issues/GEO-1903.md](issues/GEO-1903.md) |
| GEO-1904 | Vetorização por cor com eyedropper | 2.7 | Não | [issues/GEO-1904.md](issues/GEO-1904.md) |
| GEO-2001 | Band mapping | 3.2 | Não | [issues/GEO-2001.md](issues/GEO-2001.md) |
| GEO-2002 | Calcular índices | 3.2 | Não | [issues/GEO-2002.md](issues/GEO-2002.md) |
| GEO-2003 | Índices RGB aproximados | 3.2 | Não | [issues/GEO-2003.md](issues/GEO-2003.md) |
| GEO-2004 | Estatísticas zonais | 3.2 | Não | [issues/GEO-2004.md](issues/GEO-2004.md) |
| GEO-2101 | Medidas geométricas | 3.3 | Não | [issues/GEO-2101.md](issues/GEO-2101.md) |
| GEO-2102 | Operações espaciais | 3.3 | Não | [issues/GEO-2102.md](issues/GEO-2102.md) |
| GEO-2103 | Relatórios analíticos | 3.3 | Não | [issues/GEO-2103.md](issues/GEO-2103.md) |
| GEO-2201 | Slider antes/depois | 1.10 | Não | [issues/GEO-2201.md](issues/GEO-2201.md) |
| GEO-2202 | Diferença visual e por classe | 2.8 | Não | [issues/GEO-2202.md](issues/GEO-2202.md) |
| GEO-2203 | Relatório de cenário | 2.8 | Não | [issues/GEO-2203.md](issues/GEO-2203.md) |
| GEO-2301 | Export PNG composto | 1.11 | Não | [issues/GEO-2301.md](issues/GEO-2301.md) |
| GEO-2302 | Export GeoTIFF composto | 1.11 | Não | [issues/GEO-2302.md](issues/GEO-2302.md) |
| GEO-2303 | Export COG | 2.8 | Não | [issues/GEO-2303.md](issues/GEO-2303.md) |
| GEO-2304 | Pacote de auditoria | 1.11, 2.8 | Não | [issues/GEO-2304.md](issues/GEO-2304.md) |
| GEO-2305 | Metadados de proveniência em GeoTIFF/COG | 2.8 | Sim | [issues/GEO-2305.md](issues/GEO-2305.md) |
| GEO-2401 | Onboarding | 2.9 | Não | [issues/GEO-2401.md](issues/GEO-2401.md) |
| GEO-2402 | Painel simplificado | 2.9 | Não | [issues/GEO-2402.md](issues/GEO-2402.md) |
| GEO-2403 | Prompt assistant local | 2.9 | Não | [issues/GEO-2403.md](issues/GEO-2403.md) |
| GEO-2404 | Variações e escolha | 2.9 | Não | [issues/GEO-2404.md](issues/GEO-2404.md) |
| GEO-2405 | Erros amigáveis | 2.9 | Não | [issues/GEO-2405.md](issues/GEO-2405.md) |
| GEO-2406 | Biblioteca de prompts | 2.2, 2.9 | Não | [issues/GEO-2406.md](issues/GEO-2406.md) |
| GEO-2407 | Painel de referências | 2.9 | Não | [issues/GEO-2407.md](issues/GEO-2407.md) |
| GEO-2408 | Microinterações de geração | 2.9 | Não | [issues/GEO-2408.md](issues/GEO-2408.md) |
| GEO-2409 | Wizard de criação de caso de uso | 2.2 | Sim | [issues/GEO-2409.md](issues/GEO-2409.md) |
| GEO-2410 | Galeria de casos de uso | 2.2 | Não | [issues/GEO-2410.md](issues/GEO-2410.md) |
| GEO-2502 | Organizações e permissões | 2.9 | Não | [issues/GEO-2502.md](issues/GEO-2502.md) |
| GEO-2503 | Quotas | 2.9 | Não | [issues/GEO-2503.md](issues/GEO-2503.md) |
| GEO-2601 | Logs estruturados | 1.11 | Não | [issues/GEO-2601.md](issues/GEO-2601.md) |
| GEO-2602 | Métricas | 2.10 | Não | [issues/GEO-2602.md](issues/GEO-2602.md) |
| GEO-2603 | Tracing | 2.10 | Não | [issues/GEO-2603.md](issues/GEO-2603.md) |
| GEO-2604 | Dashboard operacional | 2.10 | Não | [issues/GEO-2604.md](issues/GEO-2604.md) |
| GEO-2605 | Pacote de diagnóstico por job | 2.10 | Não | [issues/GEO-2605.md](issues/GEO-2605.md) |
| GEO-2606 | Taxonomia de erros | 1.11 | Não | [issues/GEO-2606.md](issues/GEO-2606.md) |
| GEO-2701 | Dataset de regressão | 1.11 | Não | [issues/GEO-2701.md](issues/GEO-2701.md) |
| GEO-2702 | Runner de benchmark | 1.11 | Não | [issues/GEO-2702.md](issues/GEO-2702.md) |
| GEO-2703 | Scorecard | 1.11 | Não | [issues/GEO-2703.md](issues/GEO-2703.md) |
| GEO-2704 | Release gate | 2.10 | Não | [issues/GEO-2704.md](issues/GEO-2704.md) |
| GEO-2705 | Harness de captura/exportação | 0.2 parcial, 1.11 | Não | [issues/GEO-2705.md](issues/GEO-2705.md) |
| GEO-2706 | Harness de vetorização por cor | 2.10 | Não | [issues/GEO-2706.md](issues/GEO-2706.md) |
| GEO-2707 | Harness por template de caso de uso | 2.2 | Não | [issues/GEO-2707.md](issues/GEO-2707.md) |
| GEO-2801 | Revisar políticas por fonte | 1.4 parcial | Não | [issues/GEO-2801.md](issues/GEO-2801.md) |
| GEO-2802 | Bloqueios de exportação | 2.10 | Não | [issues/GEO-2802.md](issues/GEO-2802.md) |
| GEO-2803 | Metadados de simulação | 1.4 parcial | Não | [issues/GEO-2803.md](issues/GEO-2803.md) |
| GEO-2804 | Termos internos | 1.4 parcial | Não | [issues/GEO-2804.md](issues/GEO-2804.md) |
| GEO-2805 | Governança de templates sensíveis | 2.2 | Sim | [issues/GEO-2805.md](issues/GEO-2805.md) |
| GEO-2901 | Otimizar extração de patches | 3.4 | Não | [issues/GEO-2901.md](issues/GEO-2901.md) |
| GEO-2902 | Otimizar overlay tiling | 2.11, 3.4 | Não | [issues/GEO-2902.md](issues/GEO-2902.md) |
| GEO-2903 | Otimizar fila GPU | 2.11, 3.4 | Não | [issues/GEO-2903.md](issues/GEO-2903.md) |
| GEO-2904 | Limitar ROI grande | 3.4 | Não | [issues/GEO-2904.md](issues/GEO-2904.md) |
| GEO-2905 | Registro local de arquivo grande | 2.11, 3.4 | Não | [issues/GEO-2905.md](issues/GEO-2905.md) |
| GEO-2906 | Registro operacional WMS/XYZ | 2.11, 3.4 | Não | [issues/GEO-2906.md](issues/GEO-2906.md) |
| GEO-2907 | Tiling com overlap e mosaicagem | 2.11, 3.4 | Não | [issues/GEO-2907.md](issues/GEO-2907.md) |
| GEO-3001 | Ambiente beta | 1.12 | Não | [issues/GEO-3001.md](issues/GEO-3001.md) |
| GEO-3002 | Tarefas de validação | 1.12 | Não | [issues/GEO-3002.md](issues/GEO-3002.md) |
| GEO-3003 | Feedback UX | 1.12 | Não | [issues/GEO-3003.md](issues/GEO-3003.md) |
| GEO-3004 | Correção de blockers | 1.12 | Não | [issues/GEO-3004.md](issues/GEO-3004.md) |
| GEO-3101 | Inventariar mocks/stubs/fixtures | 1.12 | Não | [issues/GEO-3101.md](issues/GEO-3101.md) |
| GEO-3102 | Substituir por integrações reais | 1.12 | Não | [issues/GEO-3102.md](issues/GEO-3102.md) |
| GEO-3103 | Bloquear mocks em produção | 1.12 | Não | [issues/GEO-3103.md](issues/GEO-3103.md) |
| GEO-3104 | Revisar modularização | 1.12 | Não | [issues/GEO-3104.md](issues/GEO-3104.md) |
| GEO-3105 | Bloqueio de mocks em produção | 2.10 | Não | [issues/GEO-3105.md](issues/GEO-3105.md) |
| GEO-3201 | E2E sobre mosaico local | 2.11 | Não | [issues/GEO-3201.md](issues/GEO-3201.md) |
| GEO-3202 | E2E sobre WMS/WMTS/XYZ custom | 2.11 | Não | [issues/GEO-3202.md](issues/GEO-3202.md) |
| GEO-3203 | E2E sobre Google Satellite | 2.11 | Não | [issues/GEO-3203.md](issues/GEO-3203.md) |
| GEO-3204 | E2E múltiplos backends | 2.11 | Não | [issues/GEO-3204.md](issues/GEO-3204.md) |
| GEO-3205 | E2E análise | 3.2 | Não | [issues/GEO-3205.md](issues/GEO-3205.md) |
| GEO-3206 | E2E exportação e auditoria | 2.11 | Não | [issues/GEO-3206.md](issues/GEO-3206.md) |
| GEO-3301 | Deploy produção | 3.5 | Não | [issues/GEO-3301.md](issues/GEO-3301.md) |
| GEO-3302 | Backup e disaster recovery | 3.5 | Não | [issues/GEO-3302.md](issues/GEO-3302.md) |
| GEO-3303 | Monitoramento produção | 3.5 | Não | [issues/GEO-3303.md](issues/GEO-3303.md) |
| GEO-3304 | Plano de suporte | 3.5 | Não | [issues/GEO-3304.md](issues/GEO-3304.md) |
| GEO-3305 | Cliente GIS opcional como consumidor da API | 3.5 | Não | [issues/GEO-3305.md](issues/GEO-3305.md) |

## Issues de reestruturação (14/12/2026)

Issues criadas no GitHub na reestruturação de 14/12/2026. Não possuem código `GEO-*`/`FOUND-*`; o identificador é o número da issue no GitHub. Não possuem arquivo em `issues/`.

| Issue | Título | Milestone | Epic pai |
|---|---|---|---|
| #480 | [EPIC] Biblioteca de casos de uso e roteamento de ferramentas | 37 — Sprint 17B | — (epic raiz) |
| #481 | Lote 1 - Remover (casos 1-5): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #482 | Lote 2 - Trocar terreno (casos 6-10): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #483 | Lote 3 - Tatico e emergencia (casos 19, 32, 33): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #484 | Lote 4 - Ambiente e dano (casos 20-23, 27, 30, 31): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #485 | Lote 5 - Obras civis (casos 11-14, 18): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #486 | Lote 6 - Energia e telhados (casos 15-17): testar ferramentas e decidir roteamento | 37 — Sprint 17B | #480 |
| #487 | Molde de preset e parametros congelados por caso | 37 — Sprint 17B | #480 |
| #488 | Tabela final de roteamento e biblioteca de presets | 37 — Sprint 17B | #480 |
| #489 | Projetos: criar, salvar e carregar cenario (edicoes em camadas) | 17 — Sprint 17 | #480 |
| #490 | Ambiente local: rodar o sistema inteiro no PC do dono (WSL2/Docker) | 17 — Sprint 17 | #480 |
| #491 | Fluxo congelado: mapa, desenho, preset ou texto, Play, Aprovar/Reprovar + teste do colega | 20 — Sprint 20 | #480 |
| #492 | [EPIC] Integracao com o sistema de planejamento e encapsulamento | 38 — Sprint 18B | — (epic raiz) |
| #493 | Contrato de entrega: GeoTIFF georreferenciado + PNG + JSON de linhagem | 38 — Sprint 18B | #492 |
| #494 | API versionada sem tela: projeto, desenho, preset ou texto, Aprovar/Reprovar, exportar | 38 — Sprint 18B | #492 |
| #495 | Login delegado ao sistema maior (sem autenticacao propria) | 38 — Sprint 18B | #492 |
| #496 | Painel opcional e empacotamento em conteiner | 38 — Sprint 18B | #492 |
| #497 | Teste de contrato com sistema maior simulado | 38 — Sprint 18B | #492 |
