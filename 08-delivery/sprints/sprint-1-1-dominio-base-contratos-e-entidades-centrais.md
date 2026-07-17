# Sprint 1.1 — Domínio base, contratos e entidades centrais

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0101, GEO-0102, GEO-0103, GEO-0104, GEO-0105
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Emenda normativa — Fase A revalidada

> O schema inicial inclui Organization, Principal, UserIdentity, OrganizationMembership, Project, Artifact, WorkflowRun, Operation, Job e TaskAttempt. Toda entidade cliente-scoped nasce com tenant_id, organization_id e project_id quando aplicável. Domínio usa dataclasses, enums, value objects e protocolos puros; Pydantic fica nas bordas.

## Resultado do sprint

Domínio testável e independente de framework, pronto para ser persistido e exposto por API.

## Contexto de produto

### Persona

Desenvolvedor backend / arquiteto de domínio

### História de usuário

Como desenvolvedor backend, quero modelar projetos, cenas, camadas, fontes, aceite, jobs e contratos de backend para sustentar o fluxo principal sem acoplament…

### Contexto

O domínio é o centro do SaaS. Ele precisa representar base layer, edit layer, job, fonte e licença antes de implementar endpoints e workers.

### Caso de uso

A API cria um projeto, registra fonte, valida aceite e cria um EditJob sem depender ainda de um modelo de IA específico.

## Escopo de execução

Implementar entidades de domínio, value objects, enums, interfaces/ports e testes unitários de invariantes.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0101](../issues/GEO-0101.md) | INTEGRAL | Modelar Project, Scene e Layer | entidades criadas, camada base separada de overlay, invariantes testadas. |
| [GEO-0102](../issues/GEO-0102.md) | INTEGRAL | Modelar DataSource e ProviderPolicy | Google Satellite, WMS, WMTS, XYZ, GeoTIFF, COG, MBTiles e mosaico local representados. |
| [GEO-0103](../issues/GEO-0103.md) | INTEGRAL | Modelar LicenseAttestation | aceite por usuário/projeto/fonte/texto, expiração opcional e testes de bloqueio. |
| [GEO-0104](../issues/GEO-0104.md) | INTEGRAL | Modelar EditJob e EditOperation | operações add/remove/replace/reshape/refine/analyze/segment/vectorize, status lifecycle e testes. |
| [GEO-0105](../issues/GEO-0105.md) | INTEGRAL | Criar contratos dos backends | `ImageEditBackend`, `SegmentationBackend`, `RasterRepository`, `TileProvider`, `AnalysisBackend` e `VectorizationBackend` definidos. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Catalog`
- **Bounded Contexts envolvidos:** `Catalog`, `AI`, `Editing`, `Projects`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0101;GEO-0102;GEO-0103;GEO-0104;GEO-0105

| Partição | Issues |
|---|---:|
| AI | 1 |
| Catalog | 2 |
| Editing | 1 |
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

`/contexts/catalog`, `/contexts/ai`, `/contexts/editing`, `/contexts/projects`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Python, Pydantic/dataclasses, pytest, typing, enums, contracts internos.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

DDD, modelagem de domínio, SOLID, testes unitários, arquitetura hexagonal.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md`](../../10-audit/phase-f-reviews/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
