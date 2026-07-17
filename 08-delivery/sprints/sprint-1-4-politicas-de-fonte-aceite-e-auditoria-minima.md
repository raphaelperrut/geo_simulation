# Sprint 1.4 — Políticas de fonte, aceite e auditoria mínima

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801 parcial, GEO-2803 parcial, GEO-2804 parcial
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Emenda normativa — Fase A revalidada

> ProviderPolicy é bloqueio objetivo server-side. Attestation registra ciência/evidência, mas nunca transforma capacidade negada em permitida. Google Satellite permanece referência visual até validação jurídica específica.

## Resultado do sprint

Fluxo MVP com governança mínima de fonte e auditoria de ações críticas.

## Contexto de produto

### Persona

Usuário responsável pelo dado / gestor de projeto

### História de usuário

Como responsável pelo projeto, quero declarar que possuo direito de uso da fonte antes de editar para garantir rastreabilidade e reduzir risco de uso indevido.

### Contexto

O sistema deve tratar fontes externas e assets do usuário com políticas explícitas, aceite versionado e bloqueio server-side.

### Caso de uso

Usuário tenta editar uma fonte que exige aceite; o sistema bloqueia até o termo ser aceito e registra auditoria.

## Escopo de execução

Implementar modal de responsabilidade, persistência de LicenseAttestation, bloqueio no backend e audit log de uso da fonte.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0401](../issues/GEO-0401.md) | INTEGRAL | Modal de responsabilidade | checkbox obrigatório, texto versionado e botão Editar bloqueado até aceite. |
| [GEO-0402](../issues/GEO-0402.md) | INTEGRAL | Persistir LicenseAttestation | grava user, project, source, timestamp, versão do texto, bbox e escopo. |
| [GEO-0403](../issues/GEO-0403.md) | INTEGRAL | Bloqueio server-side | API rejeita job sem aceite válido; teste cobre bypass de frontend. |
| [GEO-0404](../issues/GEO-0404.md) | INTEGRAL | Audit log de fonte externa | registra tentativa, aceite, bbox, zoom, tiles/janelas e operação. |
| [GEO-2801](../issues/GEO-2801.md) | PARCIAL | Revisar políticas por fonte | Google Satellite, WMS custom, mosaico local, fonte pública e fonte do usuário. |
| [GEO-2803](../issues/GEO-2803.md) | PARCIAL | Metadados de simulação | output sintético rotulado, hash, prompt, engine, seed e parâmetros. |
| [GEO-2804](../issues/GEO-2804.md) | PARCIAL | Termos internos | termos versionados, aceite por usuário e texto acessível na UI. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Catalog`
- **Bounded Contexts envolvidos:** `Catalog`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0401;GEO-0402;GEO-0403;GEO-0404;GEO-2801;GEO-2803;GEO-2804

| Partição | Issues |
|---|---:|
| Catalog | 7 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/catalog`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

FastAPI, PostgreSQL, PostGIS, React modal, audit logging, Pydantic.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Segurança de produto, compliance técnico, auditoria, backend validation, UX de consentimento.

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

- ProviderPolicy precede LicenseAttestation; aceite nunca eleva uma capacidade negada.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md`](../../10-audit/phase-f-reviews/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md)
- **Ocorrências revisadas:** `7`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
