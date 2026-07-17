# Sprint 2.4 — LaMa/IOPaint para remoção e cleanup

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-1101, GEO-1102, GEO-1103
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Fluxo robusto de remoção/limpeza como ferramenta operacional do SaaS.

## Contexto de produto

### Persona

Usuário editor / analista de limpeza visual

### História de usuário

Como usuário, quero remover objetos ou artefatos pequenos e preencher a região com textura coerente do entorno.

### Contexto

Remoção/cleanup é caso de uso recorrente e exige ferramenta específica, mais previsível que edição semântica ampla.

### Caso de uso

Usuário seleciona uma mancha, veículo, sombra indesejada ou pequena edificação e executa cleanup com overlay reversível.

## Escopo de execução

Integrar LaMa/IOPaint como adapter real, expor Remove Feature e Cleanup/Refine com composição e auditoria.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-1101](../issues/GEO-1101.md) | INTEGRAL | Adapter LaMa | recebe patch+mask, retorna patch editado, roda em worker e não usa mock. |
| [GEO-1102](../issues/GEO-1102.md) | INTEGRAL | Remove Feature | usuário seleciona feição, remove, overlay gerado e rastreado. |
| [GEO-1103](../issues/GEO-1103.md) | INTEGRAL | Cleanup/Refine | máscara pequena, remove halo/mancha e resultado reversível. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Editing`
- **Bounded Contexts envolvidos:** `Editing`, `AI`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-1101;GEO-1102;GEO-1103

| Partição | Issues |
|---|---:|
| AI | 1 |
| Editing | 2 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/editing`, `/contexts/ai`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

LaMa, IOPaint, PyTorch, OpenCV, FastAPI worker, MinIO/S3.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Inpainting, adapter IA, processamento por máscara, QA visual.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md`](../../10-audit/phase-f-reviews/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
