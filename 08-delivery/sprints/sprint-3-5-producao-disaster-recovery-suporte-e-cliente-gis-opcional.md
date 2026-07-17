# Sprint 3.5 — Produção, disaster recovery, suporte e cliente GIS opcional

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 3
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-3301, GEO-3302, GEO-3303, GEO-3304, GEO-3305
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Plataforma pronta para operação institucional/produção.

## Contexto de produto

### Persona

Equipe de operação / cliente institucional

### História de usuário

Como organização, quero operar o SaaS em produção com monitoramento, backup, recuperação e possibilidade de integração via API/cliente GIS.

### Contexto

A produção requer confiabilidade operacional, segurança de secrets, backup/restore testado e suporte técnico baseado em diagnóstico.

### Caso de uso

Plataforma roda em domínio público/privado, com SSL, workers, banco, storage, alertas e cliente GIS opcional consumindo API.

## Escopo de execução

Configurar deploy produção, backup/DR, monitoramento, plano de suporte e cliente GIS opcional como consumidor leve da API.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-3301](../issues/GEO-3301.md) | INTEGRAL | Deploy produção | domínio, SSL, secrets, workers, storage, banco e filas. |
| [GEO-3302](../issues/GEO-3302.md) | INTEGRAL | Backup e disaster recovery | backup DB, backup storage, restore testado e RPO/RTO documentados. |
| [GEO-3303](../issues/GEO-3303.md) | INTEGRAL | Monitoramento produção | alertas, dashboards, filas, GPUs, erro 5xx e storage. |
| [GEO-3304](../issues/GEO-3304.md) | INTEGRAL | Plano de suporte | logs acessíveis, job replay, pacote de suporte e guia de incidentes. |
| [GEO-3305](../issues/GEO-3305.md) | INTEGRAL | Cliente GIS opcional como consumidor da API | cliente envia asset/ROI para API, acompanha job e carrega GeoTIFF/GPKG resultante, sem carregar PyTorch/modelos localmente. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Storage`
- **Bounded Contexts envolvidos:** `Processing`, `Storage`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-3302;GEO-3303;GEO-3305

| Partição | Issues |
|---|---:|
| PLATFORM | 3 |
| Processing | 1 |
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

`/contexts/processing`, `/contexts/storage`, `/platform`, `/infra`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Kubernetes ou Docker Compose endurecido, PostgreSQL, MinIO/S3, Redis, Prometheus, Grafana, OpenTelemetry.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

SRE, segurança de produção, backup/DR, integração GIS, API-first.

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

- Aplicar RPO/RTO aprovados na Fase B e provar restore integrado trimestral.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md`](../../10-audit/phase-f-reviews/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->

<!-- PHASE_G_V2_GATE_START -->
## Emenda normativa — Fase G CTO Review revalidada v2

- A conclusão desta issue/sprint não autoriza automaticamente piloto ou produção.
- O `A0_EXIT` apenas permite ao Owner decidir o início do Sprint 0.1.
- `PILOT_LAUNCH` exige Sprint 1.12 e work packages mínimos em `PHASE_G_WORK_PACKAGES.csv` com evidência válida.
- `PRODUCTION` exige Sprint 3.5, todos os gates aplicáveis `PASS` e aprovação executiva.
- Evidência `NOT_EXECUTED`, `FAIL` ou `EXPIRED` mantém o gate bloqueado.
<!-- PHASE_G_V2_GATE_END -->
