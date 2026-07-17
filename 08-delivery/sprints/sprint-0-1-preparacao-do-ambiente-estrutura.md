# Sprint 0.1 — Preparação do ambiente + estrutura

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 0
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0001, GEO-0004, GEO-0005, GEO-0201 parcial, GEO-0202 parcial
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Emenda normativa — Fase A revalidada

> Além do bootstrap, implementar import-linter/regras Ruff e TypeScript para boundaries, testes de arquitetura, gates de complexidade (400 linhas/50 linhas/CC≤10), secret scanning, dependency scanning, SBOM e verificação de licença.

## Resultado do sprint

Ambiente local reproduzível, stack mínima de desenvolvimento e base de repositório pronta para os próximos sprints.

## Contexto de produto

### Persona

Desenvolvedor full-stack / DevOps de projeto

### História de usuário

Como desenvolvedor, quero preparar a estrutura local do projeto, dependências, containers, variáveis e comandos básicos para iniciar o desenvolvimento de forma…

### Contexto

Antes de qualquer funcionalidade, o projeto precisa iniciar de forma padronizada em ambiente local, com repositório organizado, dependências controladas e coma…

### Caso de uso

Novo integrante clona o repositório, sobe a stack mínima e executa healthcheck, lint e testes sem configuração manual não documentada.

## Escopo de execução

Criar monorepo context-first com `contexts/`, composition roots em `apps/`, capacidades transversais em `platform/`, infraestrutura, arquivos de ambiente, Docker Compose inicial, Makefile/Taskfile, README de setup, gitignore, CI inicial e healthcheck mínimo.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0001](../issues/GEO-0001.md) | INTEGRAL | Criar monorepo modular | - estrutura de pastas criada;; apps, services e packages separados;; README de desenvolvimento;; lint e formatter configurados;; testes bás… |
| [GEO-0004](../issues/GEO-0004.md) | INTEGRAL | Configurar CI | - lint;; typecheck;; testes;; bloqueio de merge em falha. |
| [GEO-0005](../issues/GEO-0005.md) | INTEGRAL | ADR API-first e clientes | documentar que o backend/API é produto central; UI web é cliente principal; clientes externos são consumidores da API; cliente GIS é opcion… |
| [GEO-0201](../issues/GEO-0201.md) | PARCIAL | Configurar FastAPI | healthcheck, OpenAPI, versionamento e tratamento padrão de erros. |
| [GEO-0202](../issues/GEO-0202.md) | PARCIAL | Configurar PostgreSQL + PostGIS | migrations, extensão PostGIS, tabelas iniciais e testes de integração. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `PLATFORM` — não é Bounded Context
- **Bounded Contexts envolvidos:** Nenhum; sprint transversal de plataforma
- **Escopo:** `PLATFORM`
- **Issues cross-context:** GEO-0202

| Partição | Issues |
|---|---:|
| PLATFORM | 5 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/platform`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`, `/infra`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Docker Compose, Python 3.11+, Node.js, FastAPI, Next.js, PostgreSQL/PostGIS inicial, Redis opcional, Makefile/Taskfile, GitHub Actions/GitLab CI.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

DevOps básico, Docker, organização de monorepo, CI/CD, Python/Node tooling, boas práticas de reprodutibilidade.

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

- GEO-0004/GEO-0005 têm ownership de implementação neste sprint; ocorrências posteriores são validação/conformance.
- GEO-0201/GEO-0202 aqui são apenas scaffold local, sem schema funcional.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-0-1-preparacao-do-ambiente-estrutura.md`](../../10-audit/phase-f-reviews/sprint-0-1-preparacao-do-ambiente-estrutura.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
