# Sprint 2.6 — PowerPaint para inserção/substituição mascarada e benchmark

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-1401, GEO-1402, GEO-1403
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Resultado do sprint

Segundo backend de substituição/inserção validado comparativamente.

## Contexto de produto

### Persona

Usuário editor / equipe de qualidade IA

### História de usuário

Como usuário, quero substituir feições dentro de uma máscara e como equipe técnica quero comparar PowerPaint contra Qwen para escolher o melhor backend por cas…

### Contexto

PowerPaint pode ser útil em masked insertion/replacement. Deve entrar com benchmark, não como aposta cega.

### Caso de uso

Usuário seleciona área e substitui vegetação por estacionamento; harness compara Qwen e PowerPaint no mesmo cenário.

## Escopo de execução

Implementar adapter PowerPaint, fluxo Replace Feature e benchmark PowerPaint vs Qwen com métricas e relatório.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-1401](../issues/GEO-1401.md) | INTEGRAL | Adapter PowerPaint | recebe patch/mask/prompt, roda real, output rastreável e fallback. |
| [GEO-1402](../issues/GEO-1402.md) | INTEGRAL | Replace Feature | seleção, prompt de substituição, execução e overlay. |
| [GEO-1403](../issues/GEO-1403.md) | INTEGRAL | Benchmark PowerPaint vs Qwen | cenários iguais, métricas, relatório no harness e ajuste do roteador. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `AI`
- **Bounded Contexts envolvidos:** `AI`, `Editing`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-1401;GEO-1402;GEO-1403

| Partição | Issues |
|---|---:|
| AI | 2 |
| Editing | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/ai`, `/contexts/editing`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

PowerPaint, PyTorch, OpenCV, harness interno, PostgreSQL, MinIO/S3.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Benchmark IA, adapters, avaliação de qualidade, roteamento orientado por evidência.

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

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md`](../../10-audit/phase-f-reviews/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
