# Roadmap Operacional — SaaS de Simulação, Edição e Análise Geoespacial Assistida por IA

**Versão:** 1.7 — objetiva, com sprints operacionais e issues embutidas  

**Base:** v1.6 compactada, mantendo estrutura e rastreabilidade.  

**Regra:** implementar, testar, documentar, commitar e garantir reversibilidade antes de avançar.

---

## 1. Visão resumida

SaaS web para abrir camadas/imagens geoespaciais, selecionar AOI, editar/simular com IA, publicar overlay georreferenciado, desfazer/refazer, segmentar, vetorizar, analisar e exportar produtos auditáveis quando permitido.

**Princípios:** base imutável; overlay reversível; saída sintética rotulada; ROI/patch/máscara/tile; domínio desacoplado; sprint só avança após teste e commit.

---

## 2. Protocolo por sprint

- Implementar só o sprint atual.
- Rodar `make lint`, `make test`, `make doctor`.
- Atualizar docs/contratos afetados.
- Commitar em branch própria.
- Garantir rollback.
- Alertar antes de mudança drástica em arquitetura, API, banco, storage, engine de IA ou fluxo principal.

**DoD:** critérios atendidos; testes passam; sem mock como real; docs atualizadas; artefatos rastreáveis; commit e rollback possíveis.

---

## 3. Macroordem

```text
Fase 0 — Preparação e validação da base técnica
Fase 1 — MVP geoespacial editável
Fase 2 — SaaS operacional
Fase 3 — Plataforma avançada
```

---

## 4. Sprints operacionais


# Fase 0 — Preparação e validação da base técnica


## Sprint 0.1 — Preparação do ambiente + estrutura

*Feito:* Não feito  

*Issues relacionadas:* GEO-0001, GEO-0004, GEO-0005, GEO-0201 parcial, GEO-0202 parcial  

*Persona:* Desenvolvedor full-stack / DevOps de projeto  

*História de usuário:* Como desenvolvedor, quero preparar a estrutura local do projeto, dependências, containers, variáveis e comandos básicos para iniciar o desenvolvimento de forma…  

*Contexto:* Antes de qualquer funcionalidade, o projeto precisa iniciar de forma padronizada em ambiente local, com repositório organizado, dependências controladas e coma…  

*Caso de uso:* Novo integrante clona o repositório, sobe a stack mínima e executa healthcheck, lint e testes sem configuração manual não documentada.  

*Tarefa:* Criar monorepo, estrutura de apps/services/packages, arquivos de ambiente, Docker Compose inicial, Makefile/Taskfile, README de setup, gitignore, CI inicial e healthcheck mínimo.  


*Issues detalhadas:*


- **GEO-0001 — Criar monorepo modular:** - estrutura de pastas criada;; apps, services e packages separados;; README de desenvolvimento;; lint e formatter configurados;; testes bás…

- **GEO-0004 — Configurar CI:** - lint;; typecheck;; testes;; bloqueio de merge em falha.

- **GEO-0005 — ADR API-first e clientes:** documentar que o backend/API é produto central; UI web é cliente principal; clientes externos são consumidores da API; cliente GIS é opcion…

- **GEO-0201 — Configurar FastAPI:** healthcheck, OpenAPI, versionamento e tratamento padrão de erros.

- **GEO-0202 — Configurar PostgreSQL + PostGIS:** migrations, extensão PostGIS, tabelas iniciais e testes de integração.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Ambiente local reproduzível, stack mínima de desenvolvimento e base de repositório pronta para os próximos sprints.  

*Skills:* DevOps básico, Docker, organização de monorepo, CI/CD, Python/Node tooling, boas práticas de reprodutibilidade.  

*Tecnologias:* Docker Compose, Python 3.11+, Node.js, FastAPI, Next.js, PostgreSQL/PostGIS inicial, Redis opcional, Makefile/Taskfile, GitHub Actions/GitLab CI.  

*Arquivos/destinos:* `/README.md`, `/.env.example`, `/.gitignore`, `/docker-compose.yml`, `/Makefile`, `/apps/api`, `/apps/web`, `/infra`, `/tests`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 0.2 — Teste e validação do ambiente

*Feito:* Não feito  

*Issues relacionadas:* GEO-0004, GEO-0201, GEO-0202, GEO-1007 parcial, GEO-2705 parcial  

*Persona:* Desenvolvedor / responsável técnico por qualidade  

*História de usuário:* Como desenvolvedor, quero validar que ambiente, banco, bibliotecas geoespaciais e diagnóstico de modelos estão funcionando antes de iniciar funcionalidades dep…  

*Contexto:* Grande parte do produto depende de GDAL, PROJ, Rasterio, PostGIS, CUDA e workers. Se a base não for testada cedo, erros de ambiente podem bloquear sprints post…  

*Caso de uso:* A equipe executa um comando de diagnóstico e recebe status claro de API, banco, PostGIS, GDAL/PROJ, storage, fila e disponibilidade de GPU/modelos.  

*Tarefa:* Criar testes de ambiente, diagnóstico técnico, fixtures mínimas, smoke tests de banco/PostGIS, checagem de GDAL/PROJ/Rasterio e relatório de readiness.  


*Issues detalhadas:*


- **GEO-0004 — Configurar CI:** - lint;; typecheck;; testes;; bloqueio de merge em falha.

- **GEO-0201 — Configurar FastAPI:** healthcheck, OpenAPI, versionamento e tratamento padrão de erros.

- **GEO-0202 — Configurar PostgreSQL + PostGIS:** migrations, extensão PostGIS, tabelas iniciais e testes de integração.

- **GEO-1007 — Model Manager:** `/models/status`, `/models/config`, `/models/validate`, lazy loading, diagnóstico CUDA/GDAL/PROJ/checkpoints e fallback controlado.

- **GEO-2705 — Harness de captura/exportação:** testa CRS inválido, rotação, antimeridiano, polar, ROI grande, ROI pequena, GeoTIFF writer e fallback.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Ambiente validado tecnicamente, com diagnóstico claro para evitar avançar sobre uma base instável.  

*Skills:* Testes de infraestrutura, diagnóstico de ambiente, PostGIS, GDAL/PROJ, observabilidade inicial.  

*Tecnologias:* pytest, FastAPI TestClient, PostgreSQL/PostGIS, Rasterio, GDAL, PROJ, Docker Compose, scripts shell/Python.  

*Arquivos/destinos:* `/scripts/doctor.py`, `/tests/test_environment.py`, `/tests/fixtures/`, `/apps/api/health`, `/docs/setup/environment.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 0.3 — Fundação, arquitetura, contexto e documentação estrutural a ser seguida

*Feito:* Não feito  

*Issues relacionadas:* GEO-0002, GEO-0003, GEO-0005, ADRs obrigatórios, bounded contexts  

*Persona:* Arquiteto de software / tech lead  

*História de usuário:* Como tech lead, quero documentar arquitetura, contexto de domínio, limites entre módulos e regras de implementação para que o projeto não vire um monólito difí…  

*Contexto:* O roadmap original define DDD, ports/adapters, base imutável, overlay reversível, API-first e separação entre real/sintético. Essas regras precisam virar docum…  

*Caso de uso:* Um desenvolvedor consulta a documentação e entende onde implementar domínio, adapters, serviços, testes, rotas, workers e artefatos sem acoplar UI, banco e IA.  

*Tarefa:* Criar documentação de arquitetura, bounded contexts, regras de dependência, ADRs iniciais, padrão de commits, padrão de testes e protocolo de execução por sprint.  


*Issues detalhadas:*


- **GEO-0002 — Documentar DDD e bounded contexts:** - `docs/architecture/ddd.md` criado;; bounded contexts definidos;; ports/adapters listados;; regra de dependência do domínio documentada.

- **GEO-0003 — Criar ADRs iniciais:** - ADR para mapa frontend;; ADR para stack backend;; ADR para política do Google Satellite;; ADR para storage;; ADR para fila;; ADR para bac…

- **GEO-0005 — ADR API-first e clientes:** documentar que o backend/API é produto central; UI web é cliente principal; clientes externos são consumidores da API; cliente GIS é opcion…


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Base arquitetural clara, usada como referência obrigatória para todos os sprints seguintes.  

*Skills:* DDD, arquitetura hexagonal, documentação técnica, ADRs, governança de engenharia.  

*Tecnologias:* Markdown, ADRs, Mermaid opcional, Python packaging, TypeScript project references, tooling de lint.  

*Arquivos/destinos:* `/docs/architecture/ddd.md`, `/docs/adr/`, `/docs/engineering/sprint_protocol.md`, `/docs/engineering/coding_rules.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


# Fase 1 — MVP


## Sprint 1.1 — Domínio base, contratos e entidades centrais

*Feito:* Não feito  

*Issues relacionadas:* GEO-0101, GEO-0102, GEO-0103, GEO-0104, GEO-0105  

*Persona:* Desenvolvedor backend / arquiteto de domínio  

*História de usuário:* Como desenvolvedor backend, quero modelar projetos, cenas, camadas, fontes, aceite, jobs e contratos de backend para sustentar o fluxo principal sem acoplament…  

*Contexto:* O domínio é o centro do SaaS. Ele precisa representar base layer, edit layer, job, fonte e licença antes de implementar endpoints e workers.  

*Caso de uso:* A API cria um projeto, registra fonte, valida aceite e cria um EditJob sem depender ainda de um modelo de IA específico.  

*Tarefa:* Implementar entidades de domínio, value objects, enums, interfaces/ports e testes unitários de invariantes.  


*Issues detalhadas:*


- **GEO-0101 — Modelar Project, Scene e Layer:** entidades criadas, camada base separada de overlay, invariantes testadas.

- **GEO-0102 — Modelar DataSource e ProviderPolicy:** Google Satellite, WMS, WMTS, XYZ, GeoTIFF, COG, MBTiles e mosaico local representados.

- **GEO-0103 — Modelar LicenseAttestation:** aceite por usuário/projeto/fonte/texto, expiração opcional e testes de bloqueio.

- **GEO-0104 — Modelar EditJob e EditOperation:** operações add/remove/replace/reshape/refine/analyze/segment/vectorize, status lifecycle e testes.

- **GEO-0105 — Criar contratos dos backends:** `ImageEditBackend`, `SegmentationBackend`, `RasterRepository`, `TileProvider`, `AnalysisBackend` e `VectorizationBackend` definidos.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Domínio testável e independente de framework, pronto para ser persistido e exposto por API.  

*Skills:* DDD, modelagem de domínio, SOLID, testes unitários, arquitetura hexagonal.  

*Tecnologias:* Python, Pydantic/dataclasses, pytest, typing, enums, contracts internos.  

*Arquivos/destinos:* `/packages/domain`, `/packages/contracts`, `/tests/unit/domain`, `/docs/architecture/ddd.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.2 — API, persistência e RunRegistry mínimo

*Feito:* Não feito  

*Issues relacionadas:* GEO-0201, GEO-0202, GEO-0203, GEO-0204, GEO-0205, GEO-0206, GEO-0207  

*Persona:* Desenvolvedor backend API  

*História de usuário:* Como usuário técnico da API, quero criar projetos, registrar fontes, consultar assets e iniciar jobs com rastreabilidade mínima.  

*Contexto:* A arquitetura é API-first; a UI SaaS será cliente da API, mas scripts e clientes externos também devem ser possíveis futuramente.  

*Caso de uso:* Um cliente HTTP cria projeto, registra fonte/asset, cria um job e consulta os artefatos do run.  

*Tarefa:* Configurar FastAPI, migrations, PostgreSQL/PostGIS, repositórios, endpoints mínimos, schemas versionados, RunRegistry e estrutura lógica de artefatos.  


*Issues detalhadas:*


- **GEO-0201 — Configurar FastAPI:** healthcheck, OpenAPI, versionamento e tratamento padrão de erros.

- **GEO-0202 — Configurar PostgreSQL + PostGIS:** migrations, extensão PostGIS, tabelas iniciais e testes de integração.

- **GEO-0203 — Implementar repositórios:** repositórios de Project, Scene, Layer, DataSource, EditJob, RasterAsset e Audit.

- **GEO-0204 — Endpoints de projeto:** criar, listar, abrir, atualizar e arquivar projeto.

- **GEO-0205 — Endpoints de fonte de dados:** listar fontes padrão, cadastrar WMS/WMTS/XYZ, cadastrar mosaico local e ler política da fonte.

- **GEO-0206 — RunRegistry e estrutura de artefatos:** cada job cria `run_id`, pasta/lógica de storage, `run_metadata.json`, `model_metadata.json`, logs e artefatos recuperáveis por API.

- **GEO-0207 — Contratos HTTP mínimos:** OpenAPI documenta assets, edit, segment, vectorize, workflows, jobs e models; todos têm schemas versionados.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Backend persistente e rastreável, capaz de sustentar o fluxo MVP por API.  

*Skills:* APIs REST, persistência, migrations, PostGIS, OpenAPI, testes de integração.  

*Tecnologias:* FastAPI, SQLAlchemy, Alembic, PostgreSQL, PostGIS, Pydantic, pytest, MinIO/S3 opcional.  

*Arquivos/destinos:* `/apps/api`, `/apps/api/routes`, `/apps/api/schemas`, `/apps/api/repositories`, `/migrations`, `/tests/integration/api`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.3 — Frontend base, mapa e painel de camadas

*Feito:* Não feito  

*Issues relacionadas:* GEO-0301, GEO-0302, GEO-0303, GEO-0304, GEO-0305  

*Persona:* Usuário geoespacial / analista GIS  

*História de usuário:* Como analista, quero abrir o SaaS, visualizar mapa, trocar camada base e ver minhas camadas para iniciar uma edição geoespacial.  

*Contexto:* A experiência começa pelo mapa. O usuário precisa navegar, entender escala/coordenadas e gerenciar camadas antes de editar.  

*Caso de uso:* Usuário cria projeto, abre mapa, visualiza Google Satellite como referência e adiciona fonte WMS/WMTS/XYZ customizada.  

*Tarefa:* Criar app web, layout principal, mapa, camada base configurável, painel de camadas, troca de fontes e estados de erro amigáveis.  


*Issues detalhadas:*


- **GEO-0301 — Criar app web:** app abre, layout principal, painel lateral e área de mapa.

- **GEO-0302 — Integrar mapa:** pan/zoom, escala, coordenadas do cursor e troca de camada.

- **GEO-0303 — Adicionar Google Satellite como camada padrão:** aparece como fonte padrão, usa adapter configurável, chaves/tokens por environment variables e badge de uso sujeito a termos.

- **GEO-0304 — Adicionar WMS/WMTS/XYZ customizado:** cadastro, renderização, headers/tokens opcionais e erro amigável.

- **GEO-0305 — Painel de camadas:** lista base layers, overlays, liga/desliga, opacidade e ordem.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Primeira UI navegável e conectada à API, pronta para receber ferramentas de seleção.  

*Skills:* Frontend GIS, React, estado de UI, integração API, UX técnica.  

*Tecnologias:* Next.js, React, TypeScript, MapLibre GL JS ou OpenLayers, TanStack Query, Zustand/Redux Toolkit.  

*Arquivos/destinos:* `/apps/web`, `/apps/web/src/features/map`, `/apps/web/src/features/layers`, `/apps/web/src/api`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.4 — Políticas de fonte, aceite e auditoria mínima

*Feito:* Não feito  

*Issues relacionadas:* GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801 parcial, GEO-2803 parcial, GEO-2804 parcial  

*Persona:* Usuário responsável pelo dado / gestor de projeto  

*História de usuário:* Como responsável pelo projeto, quero declarar que possuo direito de uso da fonte antes de editar para garantir rastreabilidade e reduzir risco de uso indevido.  

*Contexto:* O sistema deve tratar fontes externas e assets do usuário com políticas explícitas, aceite versionado e bloqueio server-side.  

*Caso de uso:* Usuário tenta editar uma fonte que exige aceite; o sistema bloqueia até o termo ser aceito e registra auditoria.  

*Tarefa:* Implementar modal de responsabilidade, persistência de LicenseAttestation, bloqueio no backend e audit log de uso da fonte.  


*Issues detalhadas:*


- **GEO-0401 — Modal de responsabilidade:** checkbox obrigatório, texto versionado e botão Editar bloqueado até aceite.

- **GEO-0402 — Persistir LicenseAttestation:** grava user, project, source, timestamp, versão do texto, bbox e escopo.

- **GEO-0403 — Bloqueio server-side:** API rejeita job sem aceite válido; teste cobre bypass de frontend.

- **GEO-0404 — Audit log de fonte externa:** registra tentativa, aceite, bbox, zoom, tiles/janelas e operação.

- **GEO-2801 — Revisar políticas por fonte:** Google Satellite, WMS custom, mosaico local, fonte pública e fonte do usuário.

- **GEO-2803 — Metadados de simulação:** output sintético rotulado, hash, prompt, engine, seed e parâmetros.

- **GEO-2804 — Termos internos:** termos versionados, aceite por usuário e texto acessível na UI.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Fluxo MVP com governança mínima de fonte e auditoria de ações críticas.  

*Skills:* Segurança de produto, compliance técnico, auditoria, backend validation, UX de consentimento.  

*Tecnologias:* FastAPI, PostgreSQL, PostGIS, React modal, audit logging, Pydantic.  

*Arquivos/destinos:* `/apps/api/routes/attestations.py`, `/apps/api/domain/licensing`, `/apps/web/src/features/licensing`, `/docs/legal/source_policy.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.5 — GeoRaster Core: leitura, patch e validação geoespacial

*Feito:* Não feito  

*Issues relacionadas:* GEO-0501, GEO-0502, GEO-0503, GEO-0504, GEO-0505, GEO-0506, GEO-0507, GEO-0508  

*Persona:* Engenheiro geoespacial / desenvolvedor raster  

*História de usuário:* Como sistema, quero ler GeoTIFF/COG, calcular janelas, converter coordenadas e extrair patches com contexto para editar apenas a região necessária.  

*Contexto:* O produto só é valioso se preservar CRS, transform, bounds e resolução. Esse sprint é o núcleo técnico geoespacial do MVP.  

*Caso de uso:* Usuário desenha AOI sobre GeoTIFF/COG; sistema extrai patch RGB, máscara alinhada e metadados locais sem deslocamento.  

*Tarefa:* Implementar leitura de raster, COG window read, conversão pixel/mundo, extração de patch, escrita GeoTIFF composto, CaptureValidator, estimativa de resolução e pixel budget.  


*Issues detalhadas:*


- **GEO-0501 — Leitura de GeoTIFF:** CRS, transform, bounds, nodata, bandas e preview.

- **GEO-0502 — Leitura de COG por janela:** window read, overview, transform local e testes com COG real.

- **GEO-0503 — Conversão pixel ↔ coordenada:** conversão testada com EPSG distintos e tolerância documentada.

- **GEO-0504 — Extração de patch com contexto:** ROI + margem, clipping de borda, PNG temporário e metadata.

- **GEO-0505 — Escrita de GeoTIFF composto:** preserva CRS, transform, resolução e nodata.

- **GEO-0506 — CaptureValidator geoespacial:** bloqueia CRS inválido, EPSG ausente quando exigido, mapa rotacionado, antimeridiano, latitude polar, ROI grande demais e ROI sem área válid…

- **GEO-0507 — Estimativa de resolução nativa:** estima ground resolution da fonte, compara com resolução solicitada e alerta quando a tarefa não é compatível com o detalhe disponível.

- **GEO-0508 — Pixel budget e tamanho adaptativo de patch:** calcula tamanho do patch por aspect ratio, limite de pixels, alinhamento configurável e headroom de processamento.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Core raster confiável para alimentar IA e compor resultados sem perder georreferenciamento.  

*Skills:* Raster GIS, affine transform, CRS, COG, testes geoespaciais, processamento de imagem.  

*Tecnologias:* Rasterio, GDAL, PyProj, NumPy, rioxarray/xarray opcional, pytest.  

*Arquivos/destinos:* `/packages/geo-core`, `/packages/raster-core`, `/tests/geospatial`, `/tests/fixtures/*.tif`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.6 — Tile service e overlay georreferenciado reversível

*Feito:* Não feito  

*Issues relacionadas:* GEO-0601, GEO-0602, GEO-0603, GEO-0604, GEO-0605  

*Persona:* Usuário editor / analista visual  

*História de usuário:* Como usuário, quero ver o resultado da edição como camada sobre a base, com opacidade e possibilidade de ligar/desligar sem alterar a imagem original.  

*Contexto:* A decisão central do produto é base imutável + overlay georreferenciado. Esse sprint materializa a reversibilidade visual.  

*Caso de uso:* Após uma edição, o sistema publica tiles XYZ transparentes fora da máscara e renderiza o overlay acima da base.  

*Tarefa:* Implementar TileAddress, TilePyramid, extração de patch tileado, geração de overlay alpha, corte XYZ, endpoint e renderização no mapa.  


*Issues detalhadas:*


- **GEO-0601 — Criar TileAddress e TilePyramid:** z/x/y, bbox por tile, WebMercator e testes.

- **GEO-0602 — Extrair patch de fontes tileadas:** calcula tiles necessários, copia/baixa somente ROI + contexto, monta mosaico temporário e respeita política.

- **GEO-0603 — Gerar overlay com alpha:** alpha 0 fora da máscara, feather configurável e validação de vazamento.

- **GEO-0604 — Cortar overlay em tiles XYZ:** tiles z/x/y, storage, endpoint e omissão de tiles vazios.

- **GEO-0605 — Renderizar overlay no mapa:** overlay aparece acima da base, opacidade e liga/desliga.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Resultado da IA aparece como overlay georreferenciado e reversível no mapa.  

*Skills:* Tiling, WebMercator, alpha compositing, storage, frontend map layers.  

*Tecnologias:* Rasterio/GDAL, NumPy/OpenCV, FastAPI tile endpoints, MinIO/S3, MapLibre/OpenLayers.  

*Arquivos/destinos:* `/packages/tile-core`, `/services/tile-service`, `/apps/api/routes/tiles.py`, `/apps/web/src/features/overlays`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.7 — Geo Edit Canvas mínimo: AOI, máscara e seleção manual

*Feito:* Não feito  

*Issues relacionadas:* GEO-0701, GEO-0703, GEO-0704  

*Persona:* Usuário editor  

*História de usuário:* Como usuário, quero desenhar uma área de interesse e ajustar a máscara para controlar onde a IA pode editar.  

*Contexto:* Antes de seleção inteligente, a seleção manual precisa funcionar bem. Ela é o contrato de segurança visual do produto.  

*Caso de uso:* Usuário desenha um polígono ou usa brush para selecionar edificações/área, visualiza máscara e inicia Quick Edit.  

*Tarefa:* Implementar brush, polígono, retângulo, editor de máscara, export temporário de máscara/scribble e alinhamento com patch.  


*Issues detalhadas:*


- **GEO-0701 — Brush, polígono e retângulo:** seleção em coordenadas de tela e mapa, máscara alinhada ao patch.

- **GEO-0703 — Editor de máscara:** adicionar, remover, suavizar, inverter e limpar máscara.

- **GEO-0704 — Export temporário de máscara/scribble:** PNG, raster georreferenciado e preview.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Usuário controla exatamente a área editável no MVP.  

*Skills:* Canvas, geometria, rasterização de máscara, UX de seleção, integração mapa/API.  

*Tecnologias:* React, TypeScript, Canvas/WebGL, Konva.js/Fabric.js opcional, Shapely, Rasterio.  

*Arquivos/destinos:* `/apps/web/src/features/edit-canvas`, `/packages/geo-core/masks`, `/apps/api/routes/masks.py`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.8 — Jobs assíncronos e orquestração básica

*Feito:* Não feito  

*Issues relacionadas:* GEO-0901, GEO-0902, GEO-0903, GEO-0904  

*Persona:* Usuário final / operador do SaaS  

*História de usuário:* Como usuário, quero iniciar uma edição pesada e acompanhar seu progresso sem travar a interface.  

*Contexto:* Edição com IA é operação pesada. O sistema precisa usar fila, worker, status e artefatos por run.  

*Caso de uso:* Usuário clica gerar; API cria job pending, worker executa, UI mostra progresso e preview quando disponível.  

*Tarefa:* Configurar Redis + worker, lifecycle de EditJob, persistência de artefatos e eventos de progresso em tempo real.  


*Issues detalhadas:*


- **GEO-0901 — Configurar Redis + worker:** cria job, consulta status, cancela, retry e timeout.

- **GEO-0902 — Lifecycle de EditJob:** pending, preparing, running, compositing, publishing, completed, failed, cancelled.

- **GEO-0903 — Persistir artefatos de job:** patch, mask, scribble, prompt, output, overlay e logs.

- **GEO-0904 — Progresso em tempo real:** UI recebe eventos, mensagens claras e preview quando disponível.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Pipeline assíncrono funcional para execução de edição por IA.  

*Skills:* Filas, workers, lifecycle de jobs, storage de artefatos, UX de progresso.  

*Tecnologias:* Redis, Celery/RQ/Arq, FastAPI, MinIO/S3, WebSocket/SSE ou polling, PostgreSQL.  

*Arquivos/destinos:* `/services/worker-gpu`, `/apps/api/routes/jobs.py`, `/packages/domain/jobs`, `/apps/web/src/features/jobs`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 1.9 — Qwen Image Edit e AI Router MVP

*Feito:* Não feito  

*Issues relacionadas:* GEO-1001, GEO-1002, GEO-1004, GEO-1201, GEO-1202, GEO-1203  

*Persona:* Usuário editor / analista não técnico  

*História de usuário:* Como usuário, quero escrever uma instrução simples e obter uma edição visual dentro da AOI selecionada.  

*Contexto:* O MVP precisa de um backend real de edição. O router deve ser simples, auditável e inicialmente direcionado ao Qwen ou backend local equivalente.  

*Caso de uso:* Usuário seleciona área e escreve “transformar área em pátio pavimentado”; sistema executa Qwen Image Edit e retorna patch editado.  

*Tarefa:* Selecionar versão/licença do Qwen, implementar adapter, integrar ao worker, criar EditRouter simples e registrar decisão de roteamento.  


*Issues detalhadas:*


- **GEO-1001 — Implementar EditRouter:** regras testadas, fallback e registro da decisão.

- **GEO-1002 — Matriz operação × backend:** remove→LaMa, add/replace→Qwen/PowerPaint, path→SDXL+ControlNet, refine→LaMa/Qwen, land-use→Qwen/Text2Earth.

- **GEO-1004 — Router audit:** engine escolhido, motivos, fallbacks, parâmetros e versão.

- **GEO-1201 — Selecionar versão e licença:** licença verificada, VRAM documentada e ADR registrado.

- **GEO-1202 — Adapter QwenImageEditBackend:** recebe patch, máscara, prompt, retorna imagem e roda sem mock.

- **GEO-1203 — Quick Edit:** instrução natural, variações, escolha do usuário e overlay.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Primeira edição IA real do SaaS, integrada ao pipeline geoespacial.  

*Skills:* Integração IA, adapters, GPU inference, roteamento de backend, prompt engineering operacional.  

*Tecnologias:* Qwen Image Edit ou equivalente local, PyTorch, CUDA opcional, FastAPI, worker GPU, Pillow/OpenCV.  

*Arquivos/destinos:* `/packages/ai-backends/qwen`, `/services/worker-gpu`, `/packages/domain/router`, `/docs/adr/backend-qwen.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 1.12 — Beta MVP, correção de blockers e remoção de mocks

*Feito:* Não feito  

*Issues relacionadas:* GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104  

*Persona:* Gestor de produto / equipe de validação beta  

*História de usuário:* Como equipe do projeto, quero validar o MVP com usuários reais e remover dependências simuladas antes de avançar para produto operacional.  

*Contexto:* O MVP deve ser validado cedo. Antes de expandir recursos, é necessário corrigir blockers e impedir que mocks sejam confundidos com fluxo real.  

*Caso de uso:* Usuários selecionados executam tarefas de edição com dados licenciados; equipe coleta feedback e corrige falhas críticas.  

*Tarefa:* Preparar ambiente beta, roteiro de validação, coleta de feedback, correção de blockers, inventário e bloqueio de mocks/fakes.  


*Issues detalhadas:*


- **GEO-3001 — Ambiente beta:** deploy estável, backup, monitoramento e rollback.

- **GEO-3002 — Tarefas de validação:** edição, segmentação, vetorização, análise e exportação testadas.

- **GEO-3003 — Feedback UX:** eventos de uso, entrevistas, pontos de atrito e backlog priorizado.

- **GEO-3004 — Correção de blockers:** bugs críticos resolvidos e fluxos ajustados.

- **GEO-3101 — Inventariar mocks/stubs/fixtures:** lista completa, proprietário, motivo e plano de remoção.

- **GEO-3102 — Substituir por integrações reais:** IA real, storage real, banco real, tiles reais, export real e análise real.

- **GEO-3103 — Bloquear mocks em produção:** feature flag impede mock em prod, CI detecta adapter fake e ambiente prod falha se mock habilitado.

- **GEO-3104 — Revisar modularização:** sem god services, funções pequenas, adapters isolados e domínio limpo.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* MVP validado e tecnicamente limpo para evoluir ao SaaS operacional.  

*Skills:* Gestão de beta, QA, hardening, engenharia reversível, dívida técnica.  

*Tecnologias:* CI/CD, feature flags, pytest, logs, ambientes staging/beta, issue tracker.  

*Arquivos/destinos:* `/docs/beta/validation_plan.md`, `/docs/engineering/mock_inventory.md`, `/infra/beta`, `/tests/e2e`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


# Fase 2 — SaaS operacional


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


## Sprint 2.2 — Edit Case Registry e Template Compiler

*Feito:* Não feito  

*Issues relacionadas:* GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805  

*Persona:* Product owner / administrador de templates  

*História de usuário:* Como administrador de produto, quero cadastrar casos de uso versionados para que o SaaS gere prompts, rotas de IA, validações e outputs sem quebrar casos anter…  

*Contexto:* Prompts soltos não escalam. O roadmap passa a tratar casos de edição como especificações versionadas, auditáveis e testáveis.  

*Caso de uso:* Admin cria template “substituir vegetação por área pavimentada”, define slots, prompt interno, negative prompt, engine, quality gates e publica como experiment…  

*Tarefa:* Implementar entidades, persistência, APIs, compilador de PromptBundle, UI de wizard, galeria de casos, harness por template e governança de templates sensíveis.  


*Issues detalhadas:*


- **GEO-0106 — Modelar EditCaseTemplate e CaseRegistry:** entidades `EditCaseTemplate`, `TemplateSlot`, `TemplatePolicy`, `CaseValidationProfile` e `CaseOutputProfile`; versionamento sem sobrescrev…

- **GEO-0107 — Contrato PromptBundle:** contrato padronizado com `user_prompt`, `internal_prompt`, `negative_prompt`, `router_hints`, `postprocess_hints`, `quality_checks`, `audit…

- **GEO-0208 — Persistência do Edit Case Registry:** migrations para famílias, templates, slots, políticas, variantes, profiles e release approvals; endpoints CRUD internos; auditoria de publi…

- **GEO-0209 — Endpoint de compilação de template:** `POST /templates/{template_id}/compile` valida slots, fonte, licença, política de sensibilidade e retorna PromptBundle sem executar IA.

- **GEO-1005 — Roteamento com hints de template:** templates podem sugerir engine, pós-processamento, validação e vetorização sem acoplar a UI ao backend.

- **GEO-1006 — Roteamento dirigido por template:** `TemplateRouterHints` influenciam engine, fallback, pré-processamento, pós-processamento e checks sem acoplar UI ao backend; decisão regist…

- **GEO-1607 — Quality gates por template:** cada template define limites de outside-mask, alpha leakage, preservação de entorno, contaminação de guidance e objetos proibidos; output r…

- **GEO-2406 — Biblioteca de prompts:** busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto.

- **GEO-2409 — Wizard de criação de caso de uso:** formulário web para cadastrar caso; gera preview do prompt; mostra slots editáveis; valida riscos; salva template experimental; permite dup…

- **GEO-2410 — Galeria de casos de uso:** usuário escolhe caso por categoria, vê descrição, exemplos, campos obrigatórios, status experimental/restrito e outputs esperados.

- **GEO-2707 — Harness por template de caso de uso:** cada template publicado possui fixture, prompt, máscara, métricas automáticas e baseline; release falha se template estável regredir.

- **GEO-2805 — Governança de templates sensíveis:** templates sensíveis exigem rótulo sintético, revisão humana configurável, política de uso permitido/bloqueado, bloqueio de export sem metad…


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Sistema extensível por casos de uso, com governança, versionamento e testes.  

*Skills:* Product engineering, template systems, prompt orchestration, governança, backend/frontend integration.  

*Tecnologias:* FastAPI, Pydantic, PostgreSQL, React, JSON Schema, pytest, harness interno.  

*Arquivos/destinos:* `/packages/domain/edit_cases`, `/apps/api/routes/edit_cases.py`, `/apps/web/src/features/edit-cases`, `/docs/templates`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 2.4 — LaMa/IOPaint para remoção e cleanup

*Feito:* Não feito  

*Issues relacionadas:* GEO-1101, GEO-1102, GEO-1103  

*Persona:* Usuário editor / analista de limpeza visual  

*História de usuário:* Como usuário, quero remover objetos ou artefatos pequenos e preencher a região com textura coerente do entorno.  

*Contexto:* Remoção/cleanup é caso de uso recorrente e exige ferramenta específica, mais previsível que edição semântica ampla.  

*Caso de uso:* Usuário seleciona uma mancha, veículo, sombra indesejada ou pequena edificação e executa cleanup com overlay reversível.  

*Tarefa:* Integrar LaMa/IOPaint como adapter real, expor Remove Feature e Cleanup/Refine com composição e auditoria.  


*Issues detalhadas:*


- **GEO-1101 — Adapter LaMa:** recebe patch+mask, retorna patch editado, roda em worker e não usa mock.

- **GEO-1102 — Remove Feature:** usuário seleciona feição, remove, overlay gerado e rastreado.

- **GEO-1103 — Cleanup/Refine:** máscara pequena, remove halo/mancha e resultado reversível.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Fluxo robusto de remoção/limpeza como ferramenta operacional do SaaS.  

*Skills:* Inpainting, adapter IA, processamento por máscara, QA visual.  

*Tecnologias:* LaMa, IOPaint, PyTorch, OpenCV, FastAPI worker, MinIO/S3.  

*Arquivos/destinos:* `/packages/ai-backends/lama`, `/services/worker-gpu/lama_worker.py`, `/docs/adr/backend-lama.md`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 2.6 — PowerPaint para inserção/substituição mascarada e benchmark

*Feito:* Não feito  

*Issues relacionadas:* GEO-1401, GEO-1402, GEO-1403  

*Persona:* Usuário editor / equipe de qualidade IA  

*História de usuário:* Como usuário, quero substituir feições dentro de uma máscara e como equipe técnica quero comparar PowerPaint contra Qwen para escolher o melhor backend por cas…  

*Contexto:* PowerPaint pode ser útil em masked insertion/replacement. Deve entrar com benchmark, não como aposta cega.  

*Caso de uso:* Usuário seleciona área e substitui vegetação por estacionamento; harness compara Qwen e PowerPaint no mesmo cenário.  

*Tarefa:* Implementar adapter PowerPaint, fluxo Replace Feature e benchmark PowerPaint vs Qwen com métricas e relatório.  


*Issues detalhadas:*


- **GEO-1401 — Adapter PowerPaint:** recebe patch/mask/prompt, roda real, output rastreável e fallback.

- **GEO-1402 — Replace Feature:** seleção, prompt de substituição, execução e overlay.

- **GEO-1403 — Benchmark PowerPaint vs Qwen:** cenários iguais, métricas, relatório no harness e ajuste do roteador.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Segundo backend de substituição/inserção validado comparativamente.  

*Skills:* Benchmark IA, adapters, avaliação de qualidade, roteamento orientado por evidência.  

*Tecnologias:* PowerPaint, PyTorch, OpenCV, harness interno, PostgreSQL, MinIO/S3.  

*Arquivos/destinos:* `/packages/ai-backends/powerpaint`, `/packages/test-harness/benchmarks/powerpaint_vs_qwen`, `/docs/reports/backend_benchmarks`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 2.7 — Segmentação semântica, raster classificado e vetorização

*Feito:* Não feito  

*Issues relacionadas:* GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904  

*Persona:* Analista GIS / usuário de dados vetoriais  

*História de usuário:* Como analista GIS, quero transformar máscaras e classificações em vetores com atributos para usar em fluxos GIS externos.  

*Contexto:* O SaaS não deve produzir só imagem. Máscaras e rasters editados precisam virar vetores e estatísticas.  

*Caso de uso:* Usuário segmenta edificações, corrige classe, vetoriza polígonos e exporta GeoPackage/GeoJSON com área calculada.  

*Tarefa:* Implementar classes semânticas iniciais, raster classificado, correção manual, polygonize, skeletonize, export vetorial e vetorização por cor com eyedropper.  


*Issues detalhadas:*


- **GEO-1801 — Modelo semântico inicial:** classes água, vegetação, solo exposto, área construída, vias e edificações.

- **GEO-1802 — Raster classificado:** legenda, estatística de área e export.

- **GEO-1803 — Correção manual da classificação:** usuário corrige classe, salva nova máscara/raster e audita alteração.

- **GEO-1901 — Polygonize:** máscara vira polígono, limpeza morfológica, simplificação e área.

- **GEO-1902 — Skeletonize/vetorização linear:** via/drenagem vira linha, poda de ramos e comprimento.

- **GEO-1903 — Export vetorial:** GeoJSON, GeoPackage, FlatGeobuf e CRS preservado.

- **GEO-1904 — Vetorização por cor com eyedropper:** usuário amostra uma cor no raster, define tolerância, executa limpeza morfológica, polygonize, simplificação e cálculo de área.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Capacidade GIS operacional de extrair dados vetoriais dos resultados.  

*Skills:* Segmentação semântica, morfologia raster, polygonize, skeletonize, export GIS.  

*Tecnologias:* GDAL/OGR, Rasterio, GeoPandas, Shapely, scikit-image, OpenCV, Fiona.  

*Arquivos/destinos:* `/services/vectorization-service`, `/packages/vector-core`, `/apps/web/src/features/vectorization`, `/tests/geospatial/vectorization`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 2.9 — UX SaaS completa, multi-tenant e quotas

*Feito:* Não feito  

*Issues relacionadas:* GEO-2401, GEO-2402, GEO-2403, GEO-2404, GEO-2405, GEO-2406, GEO-2407, GEO-2408, GEO-2502, GEO-2503  

*Persona:* Usuário final / administrador de organização  

*História de usuário:* Como usuário de uma organização, quero uma experiência guiada, com templates, variações, referências, permissões e limites claros de uso.  

*Contexto:* O produto operacional precisa sair do modo técnico e virar SaaS utilizável por usuários reais.  

*Caso de uso:* Admin cria organização, define membros/quotas; usuário faz onboarding, escolhe Quick Edit, usa template e gera variações.  

*Tarefa:* Completar onboarding, painel simplificado, prompt assistant, variações, biblioteca de prompts, painel de referências, microinterações, organizações/permissões e quotas.  


*Issues detalhadas:*


- **GEO-2401 — Onboarding:** criar conta, projeto, escolher fonte e tutorial guiado.

- **GEO-2402 — Painel simplificado:** Quick Edit, Guided Edit, Cleanup, Segment e Analyze.

- **GEO-2403 — Prompt assistant local:** sugere prompt, transforma intenção em prompt técnico e registra prompt final.

- **GEO-2404 — Variações e escolha:** gera variações, compara lado a lado, aceita uma e descarta outras.

- **GEO-2405 — Erros amigáveis:** mensagens claras para fonte, licença, bandas, ROI, IA, VRAM e export.

- **GEO-2406 — Biblioteca de prompts:** busca, categorias, favoritos, recentes, templates versionados, templates experimentais marcados e histórico por usuário/projeto.

- **GEO-2407 — Painel de referências:** anexar/remover referência, visualizar miniatura, abrir preview, usar referência no job e registrar referência na auditoria.

- **GEO-2408 — Microinterações de geração:** fases de processamento têm mensagens claras, progresso, estimativa, aviso de demora e ação de cancelar.

- **GEO-2502 — Organizações e permissões:** owner, admin, editor, viewer e isolamento por organização.

- **GEO-2503 — Quotas:** limite de jobs, área editada, storage, exportação e workers.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* SaaS operacional com UX de produto, governança por organização e controle de consumo.  

*Skills:* Product UX, frontend state, authz, quotas, templates, experiência de geração.  

*Tecnologias:* Next.js, React, TypeScript, FastAPI, PostgreSQL, Redis, auth provider/JWT.  

*Arquivos/destinos:* `/apps/web/src/features/onboarding`, `/apps/web/src/features/templates`, `/apps/api/routes/organizations.py`, `/packages/domain/quotas`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 2.10 — Observabilidade, diagnóstico, harness e governança operacional

*Feito:* Não feito  

*Issues relacionadas:* GEO-2602, GEO-2603, GEO-2604, GEO-2605, GEO-2704, GEO-2706, GEO-2802, GEO-3105  

*Persona:* Operador da plataforma / equipe de suporte  

*História de usuário:* Como operador, quero métricas, tracing, dashboard, pacote diagnóstico e release gates para operar o SaaS com segurança.  

*Contexto:* Sem observabilidade e gates, a qualidade dos modelos e do pipeline degrada silenciosamente.  

*Caso de uso:* Job falha; suporte baixa diagnostic bundle e dashboard mostra falha por engine/VRAM/ROI. Release é bloqueado por regressão.  

*Tarefa:* Implementar métricas, tracing, dashboard, diagnostic bundle, release gate, harness de vetorização por cor, bloqueios de exportação e bloqueio de mocks em produção.  


*Issues detalhadas:*


- **GEO-2602 — Métricas:** jobs por engine, falhas, tempo médio, GPU, storage e tiles.

- **GEO-2603 — Tracing:** API → job → worker → storage rastreável.

- **GEO-2604 — Dashboard operacional:** filas, GPUs, jobs falhos, tempo médio e storage.

- **GEO-2605 — Pacote de diagnóstico por job:** gera bundle sanitizado com contexto, artefatos, logs, parâmetros, versões e erros.

- **GEO-2704 — Release gate:** bloqueia release com regressão severa ou mock em fluxo principal.

- **GEO-2706 — Harness de vetorização por cor:** testa eyedropper, tolerância, limpeza morfológica, polygonize, cálculo de área e export CRS.

- **GEO-2802 — Bloqueios de exportação:** export bloqueado quando fonte não permite, segundo aceite quando necessário e audit log.

- **GEO-3105 — Bloqueio de mocks em produção:** CI/CD e startup de produção falham se qualquer adapter mock estiver habilitado no fluxo principal.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Operação madura o suficiente para Release Candidate.  

*Skills:* Observabilidade, SRE, qualidade de IA, segurança operacional, diagnóstico.  

*Tecnologias:* OpenTelemetry, Prometheus, Grafana, structured logging, pytest/harness, CI/CD.  

*Arquivos/destinos:* `/infra/observability`, `/services/diagnostics`, `/packages/test-harness`, `/docs/operations`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 3.1 — Text2Earth-inpainting experimental

*Feito:* Não feito  

*Issues relacionadas:* GEO-1501, GEO-1502, GEO-1503  

*Persona:* Pesquisador aplicado / equipe de IA geoespacial  

*História de usuário:* Como pesquisador aplicado, quero testar backend especializado geoespacial para mudanças semânticas de uso do solo sem comprometer o fluxo principal.  

*Contexto:* Text2Earth deve ser experimental/desligável. Só vira backend operacional se superar alternativas no harness.  

*Caso de uso:* Equipe compara mudança vegetação→urbano em Text2Earth, Qwen e PowerPaint usando fixtures licenciadas.  

*Tarefa:* Executar modelo local real, criar adapter isolado e harness de land-use change.  


*Issues detalhadas:*


- **GEO-1501 — Execução local real:** modelo baixa, ambiente reproduzível, inferência real e limitações documentadas.

- **GEO-1502 — Adapter Text2Earth:** interface igual aos outros backends, input/output padronizados e isolamento.

- **GEO-1503 — Harness de land-use change:** cenários vegetação→urbano, solo→estacionamento, água→solo e comparação.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Backend experimental avaliado com evidência técnica.  

*Skills:* Pesquisa aplicada, integração de modelo, benchmark, feature flags.  

*Tecnologias:* Text2Earth-inpainting, PyTorch, CUDA, harness interno, Docker.  

*Arquivos/destinos:* `/packages/ai-backends/text2earth`, `/docs/experiments/text2earth.md`, `/packages/test-harness/land_use_change`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 3.2 — Índices espectrais e estatísticas zonais

*Feito:* Não feito  

*Issues relacionadas:* GEO-2001, GEO-2002, GEO-2003, GEO-2004  

*Persona:* Analista ambiental/agro/geoespacial  

*História de usuário:* Como analista, quero calcular índices espectrais quando houver bandas adequadas e índices RGB aproximados quando só houver RGB.  

*Contexto:* A imagem generativa não substitui dado técnico; índices reais dependem de bandas reais. O sistema deve validar bandas e avisar limitações.  

*Caso de uso:* Usuário carrega COG multibanda, mapeia Red/NIR/SWIR, calcula NDVI/NDWI/NDBI e estatísticas por ROI.  

*Tarefa:* Implementar band mapping, cálculo de índices, índices RGB aproximados e estatísticas zonais por ROI/classe/vetor.  


*Issues detalhadas:*


- **GEO-2001 — Band mapping:** usuário mapeia Red, Green, Blue, NIR, SWIR; sistema valida bandas.

- **GEO-2002 — Calcular índices:** NDVI, NDWI, NDMI, NDBI, SAVI, EVI e BSI quando bandas existirem.

- **GEO-2003 — Índices RGB aproximados:** VARI, GLI, ExG, ExR e TGI com aviso de limitação.

- **GEO-2004 — Estatísticas zonais:** estatísticas por ROI, classe, polígono ou camada vetorial.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Análise espectral e zonal incorporada à plataforma.  

*Skills:* Sensoriamento remoto, análise raster, estatística zonal, validação de bandas.  

*Tecnologias:* Rasterio, NumPy, xarray/rioxarray, GeoPandas, rasterstats opcional.  

*Arquivos/destinos:* `/services/analysis-service`, `/packages/analysis-core`, `/apps/web/src/features/analysis`, `/tests/geospatial/indices`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


## Sprint 3.3 — Motor geoespacial analítico e relatórios

*Feito:* Não feito  

*Issues relacionadas:* GEO-2101, GEO-2102, GEO-2103  

*Persona:* Analista GIS / gestor técnico  

*História de usuário:* Como analista, quero calcular medidas, operações espaciais e relatórios para transformar edições e vetores em decisão.  

*Contexto:* Depois de editar/segmentar/vetorizar, o usuário precisa medir, comparar e documentar resultados.  

*Caso de uso:* Usuário calcula área adicionada, distância até via, interseção com zona de interesse e gera relatório PDF/HTML.  

*Tarefa:* Implementar medidas geométricas, buffers/interseções/uniões/diferenças/distâncias, consulta por bbox e relatórios analíticos.  


*Issues detalhadas:*


- **GEO-2101 — Medidas geométricas:** área, perímetro, comprimento e centroides.

- **GEO-2102 — Operações espaciais:** buffer, interseção, união, diferença, distância e consulta por bbox.

- **GEO-2103 — Relatórios analíticos:** tabelas, gráficos, export HTML/PDF e pacote de resultados.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Plataforma passa de editor visual para ambiente de análise geoespacial.  

*Skills:* GIS vetorial, PostGIS, relatórios, análise espacial.  

*Tecnologias:* PostGIS, Shapely, GeoPandas, Fiona, Jinja2, matplotlib opcional.  

*Arquivos/destinos:* `/packages/analysis-core/vector_ops`, `/services/analysis-service`, `/apps/api/routes/analysis.py`, `/docs/reports`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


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


## Sprint 3.5 — Produção, disaster recovery, suporte e cliente GIS opcional

*Feito:* Não feito  

*Issues relacionadas:* GEO-3301, GEO-3302, GEO-3303, GEO-3304, GEO-3305  

*Persona:* Equipe de operação / cliente institucional  

*História de usuário:* Como organização, quero operar o SaaS em produção com monitoramento, backup, recuperação e possibilidade de integração via API/cliente GIS.  

*Contexto:* A produção requer confiabilidade operacional, segurança de secrets, backup/restore testado e suporte técnico baseado em diagnóstico.  

*Caso de uso:* Plataforma roda em domínio público/privado, com SSL, workers, banco, storage, alertas e cliente GIS opcional consumindo API.  

*Tarefa:* Configurar deploy produção, backup/DR, monitoramento, plano de suporte e cliente GIS opcional como consumidor leve da API.  


*Issues detalhadas:*


- **GEO-3301 — Deploy produção:** domínio, SSL, secrets, workers, storage, banco e filas.

- **GEO-3302 — Backup e disaster recovery:** backup DB, backup storage, restore testado e RPO/RTO documentados.

- **GEO-3303 — Monitoramento produção:** alertas, dashboards, filas, GPUs, erro 5xx e storage.

- **GEO-3304 — Plano de suporte:** logs acessíveis, job replay, pacote de suporte e guia de incidentes.

- **GEO-3305 — Cliente GIS opcional como consumidor da API:** cliente envia asset/ROI para API, acompanha job e carrega GeoTIFF/GPKG resultante, sem carregar PyTorch/modelos localmente.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Plataforma pronta para operação institucional/produção.  

*Skills:* SRE, segurança de produção, backup/DR, integração GIS, API-first.  

*Tecnologias:* Kubernetes ou Docker Compose endurecido, PostgreSQL, MinIO/S3, Redis, Prometheus, Grafana, OpenTelemetry.  

*Arquivos/destinos:* `/infra/prod`, `/infra/k8s`, `/docs/operations`, `/docs/disaster_recovery.md`, `/clients/gis-optional`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.


---

## 5. Checklist de passagem

- [ ] `Feito: Sim` no sprint anterior.
- [ ] Testes passaram.
- [ ] Commit criado.
- [ ] Rollback possível.
- [ ] Docs atualizadas.
- [ ] Sem mock/fake como real.
- [ ] Mudança drástica comunicada.
- [ ] Artefatos/logs/metadados rastreáveis.


## 6. Branch e commit

**Branch:** `sprint/<numero>-<slug>`  
**Commit:** `sprint <numero>: <entrega objetiva>`


## 7. Observação final

Esta v1.7 substitui a v1.6 como roteiro operacional enxuto. O roadmap técnico segue como arquitetura-alvo.
