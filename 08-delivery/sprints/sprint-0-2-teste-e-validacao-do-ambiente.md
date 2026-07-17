# Sprint 0.2 — Teste e validação do ambiente

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 0
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0004, GEO-0201, GEO-0202, GEO-1007 parcial, GEO-2705 parcial
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Emenda normativa — Fase A revalidada

> `make doctor` deve testar Keycloak/OIDC, resolução de Principal/tenancy, acesso aos buckets S3/MinIO, Redis, PostgreSQL/PostGIS, GDAL/PROJ, CUDA, ProviderPolicy engine e RemoteSourceGateway/egress.

## Resultado do sprint

Ambiente validado tecnicamente, com diagnóstico claro para evitar avançar sobre uma base instável.

## Contexto de produto

### Persona

Desenvolvedor / responsável técnico por qualidade

### História de usuário

Como desenvolvedor, quero validar que ambiente, banco, bibliotecas geoespaciais e diagnóstico de modelos estão funcionando antes de iniciar funcionalidades dep…

### Contexto

Grande parte do produto depende de GDAL, PROJ, Rasterio, PostGIS, CUDA e workers. Se a base não for testada cedo, erros de ambiente podem bloquear sprints post…

### Caso de uso

A equipe executa um comando de diagnóstico e recebe status claro de API, banco, PostGIS, GDAL/PROJ, storage, fila e disponibilidade de GPU/modelos.

## Escopo de execução

Criar testes de ambiente, diagnóstico técnico, fixtures mínimas, smoke tests de banco/PostGIS, checagem de GDAL/PROJ/Rasterio e relatório de readiness.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0004](../issues/GEO-0004.md) | INTEGRAL | Configurar CI | - lint;; typecheck;; testes;; bloqueio de merge em falha. |
| [GEO-0201](../issues/GEO-0201.md) | INTEGRAL | Configurar FastAPI | healthcheck, OpenAPI, versionamento e tratamento padrão de erros. |
| [GEO-0202](../issues/GEO-0202.md) | INTEGRAL | Configurar PostgreSQL + PostGIS | migrations, extensão PostGIS, tabelas iniciais e testes de integração. |
| [GEO-1007](../issues/GEO-1007.md) | PARCIAL | Model Manager | `/models/status`, `/models/config`, `/models/validate`, lazy loading, diagnóstico CUDA/GDAL/PROJ/checkpoints e fallback controlado. |
| [GEO-2705](../issues/GEO-2705.md) | PARCIAL | Harness de captura/exportação | testa CRS inválido, rotação, antimeridiano, polar, ROI grande, ROI pequena, GeoTIFF writer e fallback. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Raster`
- **Bounded Contexts envolvidos:** `AI`, `Raster`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-0202;GEO-1007;GEO-2705

| Partição | Issues |
|---|---:|
| AI | 1 |
| PLATFORM | 3 |
| Raster | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/ai`, `/contexts/raster`, `/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

pytest, FastAPI TestClient, PostgreSQL/PostGIS, Rasterio, GDAL, PROJ, Docker Compose, scripts shell/Python.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Testes de infraestrutura, diagnóstico de ambiente, PostGIS, GDAL/PROJ, observabilidade inicial.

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

- Não recriar CI, FastAPI ou PostGIS; validar os artefatos de 0.1 e produzir evidências de doctor/smoke.
- GEO-2705 permanece harness parcial.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-0-2-teste-e-validacao-do-ambiente.md`](../../10-audit/phase-f-reviews/sprint-0-2-teste-e-validacao-do-ambiente.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
