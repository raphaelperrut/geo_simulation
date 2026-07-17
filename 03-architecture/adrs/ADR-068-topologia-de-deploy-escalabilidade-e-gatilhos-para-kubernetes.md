# ADR-068 — Topologia de deploy, escalabilidade e gatilhos para Kubernetes

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Deployment architecture
- **Issues:** GEO-3301, GEO-3303, GEO-2902, GEO-2903, FOUND-0050
- **Depende de:** ADR-008, ADR-039, ADR-052, ADR-060, ADR-064
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Docker Compose era primeira implantação e Kubernetes fora do MVP, mas faltavam fronteiras de escala, separação de workers e critérios objetivos de evolução.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Compose endurecido inicial + escala por componentes
- Kubernetes obrigatório desde o início
- Aplicação monolítica com GPU no processo da API
- Serverless para todos os workloads geoespaciais

## Decisão

- A topologia inicial usa Docker Compose endurecido: edge/Traefik, web, API stateless, PostgreSQL/PostGIS, Redis, object storage, Keycloak, tile service e observabilidade; worker GPU pode estar em host dedicado.
- API, tile service e workers são horizontalmente escaláveis quando estado é externalizado. Filas CPU, GPU, export, analysis e maintenance são separadas.
- GPU runtime não roda no processo da API. Workers têm resource limits, health, drain e cancelamento cooperativo.
- Kubernetes só é adotado por ADR sucessor quando métricas demonstrarem necessidade: múltiplos hosts/zonas, autoscaling, isolamento, rollout ou operação que Compose não atende com segurança.
- Produção define RPO/RTO, backup, restore, monitoramento e runbooks antes da declaração de prontidão.

## Consequências

- Menor complexidade inicial.
- Single-host pode limitar disponibilidade até evolução.
- Contratos permitem separar componentes depois.
- Triggers evitam adoção prematura de Kubernetes.

## Invariantes e restrições

- Componente stateless não grava estado local autoritativo.
- GPU não compartilha lifecycle com request API.
- Scale-out não muda semântica de job/evento.
- Produção não é declarada sem DR testado.

## Migração e rollback

Componentes podem ser consolidados fisicamente sem fundir contratos/ownership. Migração para orquestrador preserva imagens, configs e volumes/serviços autoritativos.

## Evidências e validação

- compose doctor
- worker drain/failure
- horizontal API/tile smoke
- restore drill
- capacity benchmark contra SLO

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
