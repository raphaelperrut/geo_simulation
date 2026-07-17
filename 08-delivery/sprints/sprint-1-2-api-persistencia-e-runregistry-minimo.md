# Sprint 1.2 — API, persistência e RunRegistry mínimo

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0201, GEO-0202, GEO-0203, GEO-0204, GEO-0205, GEO-0206, GEO-0207
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Emenda normativa — Fase A revalidada

> Implementar a camada `application` dentro de cada contexto owner, UnitOfWork, TransactionManager, Transactional Outbox, idempotency_key, operation_fingerprint, input_hash, contract testing e ownership explícito de schemas/tabelas; pacote horizontal global de application é proibido.

## Resultado do sprint

Backend persistente e rastreável, capaz de sustentar o fluxo MVP por API.

## Contexto de produto

### Persona

Desenvolvedor backend API

### História de usuário

Como usuário técnico da API, quero criar projetos, registrar fontes, consultar assets e iniciar jobs com rastreabilidade mínima.

### Contexto

A arquitetura é API-first; a UI SaaS será cliente da API, mas scripts e clientes externos também devem ser possíveis futuramente.

### Caso de uso

Um cliente HTTP cria projeto, registra fonte/asset, cria um job e consulta os artefatos do run.

## Escopo de execução

Configurar FastAPI, migrations, PostgreSQL/PostGIS, repositórios, endpoints mínimos, schemas versionados, RunRegistry e estrutura lógica de artefatos.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0201](../issues/GEO-0201.md) | INTEGRAL | Configurar FastAPI | healthcheck, OpenAPI, versionamento e tratamento padrão de erros. |
| [GEO-0202](../issues/GEO-0202.md) | INTEGRAL | Configurar PostgreSQL + PostGIS | migrations, extensão PostGIS, tabelas iniciais e testes de integração. |
| [GEO-0203](../issues/GEO-0203.md) | INTEGRAL | Implementar repositórios | repositórios de Project, Scene, Layer, DataSource, EditJob, RasterAsset e Audit. |
| [GEO-0204](../issues/GEO-0204.md) | INTEGRAL | Endpoints de projeto | criar, listar, abrir, atualizar e arquivar projeto. |
| [GEO-0205](../issues/GEO-0205.md) | INTEGRAL | Endpoints de fonte de dados | listar fontes padrão, cadastrar WMS/WMTS/XYZ, cadastrar mosaico local e ler política da fonte. |
| [GEO-0206](../issues/GEO-0206.md) | INTEGRAL | RunRegistry e estrutura de artefatos | cada job cria `run_id`, pasta/lógica de storage, `run_metadata.json`, `model_metadata.json`, logs e artefatos recuperáveis por API. |
| [GEO-0207](../issues/GEO-0207.md) | INTEGRAL | Contratos HTTP mínimos | OpenAPI documenta assets, edit, segment, vectorize, workflows, jobs e models; todos têm schemas versionados. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Projects`
- **Bounded Contexts envolvidos:** `Catalog`, `Processing`, `Projects`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-0202;GEO-0203;GEO-0206

| Partição | Issues |
|---|---:|
| Catalog | 1 |
| PLATFORM | 4 |
| Processing | 1 |
| Projects | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/catalog`, `/contexts/processing`, `/contexts/projects`, `/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

FastAPI, SQLAlchemy, Alembic, PostgreSQL, PostGIS, Pydantic, pytest, MinIO/S3 opcional.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

APIs REST, persistência, migrations, PostGIS, OpenAPI, testes de integração.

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

- GEO-0201/GEO-0202 assumem aqui a implementação funcional final sobre o scaffold validado.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-2-api-persistencia-e-runregistry-minimo.md`](../../10-audit/phase-f-reviews/sprint-1-2-api-persistencia-e-runregistry-minimo.md)
- **Ocorrências revisadas:** `7`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
